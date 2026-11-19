#!/usr/bin/env python3
"""Convert the cached WordPress REST API export into Pelican content files.

Reads .wp-import-cache/ (see fetch.py), downloads referenced media into
content/images/, and (re)writes the content files listed in POSTS/PAGES.

Usage:
    python3 tools/wp-import/convert.py [--dry-run]
"""

import hashlib
import html
import json
import os
import re
import sys
import urllib.request
from html.parser import HTMLParser

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CACHE = os.path.join(REPO, ".wp-import-cache")
CONTENT = os.path.join(REPO, "content")
IMAGES = os.path.join(CONTENT, "images")
PDFS = os.path.join(CONTENT, "pdfs")
BASE = "https://michal.parusinski.me"
UPLOADS = BASE + "/wp-content/uploads/"

# WP post id -> (target path relative to content/, format)
POSTS = {
    152: ("a-kennel-in-blender.md", "md"),
    71: ("choosing-wordpress-over-hugo.md", "md"),
    48: ("managing-secrets-in-nix.md", "md"),
    67: ("switching-systemd-boot-to-grub.md", "md"),
    63: ("switching_low_and_high_dpi.md", "md"),
    58: ("managing-users-mariadb-with-nix.md", "md"),
    53: ("how-i-publish-my-blog-with-nix.md", "md"),
    44: ("converting-arch-with-btrfs-to-nixos.md", "md"),
    41: ("docker2appimage.rst", "rst"),
    38: ("project-pixel-pal-progress.rst", "rst"),
    35: ("project-pixel-pal-data-augmentation.rst", "rst"),
    32: ("project-pixel-pal-training-models.rst", "rst"),
    29: ("project-pixel-pal-metrics.rst", "rst"),
    26: ("project-pixel-pal-data.rst", "rst"),
    23: ("project-pixel-pal-start.rst", "rst"),
    19: ("snap-packages-more-popular-than-flatpak-or-appimages.rst", "rst"),
}
# WP page id -> (target path relative to content/, format, keep_repo_title)
# note: WP page 118 (contact) is intentionally NOT imported; its old URL
# serves a redirect stub (see content/extra/ in pelicanconf.py)
PAGES = {
    105: ("pages/about.rst", "rst", True),
    3: ("pages/privacy-policy.rst", "rst", False),
}

# Descriptive local names for media (matched on the uploads path suffix).
MANUAL_MEDIA_NAMES = {
    "2026/09/1-Object_web_cc.webm": "kennel-1-object.webm",
    "2026/09/2-Hole_web_cc.webm": "kennel-2-hole.webm",
    "2026/09/4-Roof_web_cc.webm": "kennel-4-roof.webm",
    "2026/09/5-TextureProblem_web_cc.webm": "kennel-5-texture-problem.webm",
    "2026/09/6-FixingUVUnwrapping_web_cc.webm": "kennel-6-fixing-uv-unwrapping.webm",
    "2026/09/7-UVUnwrapped_web_cc.webm": "kennel-7-uv-unwrapped.webm",
    "2026/09/Kennel2_web.glb": "kennel2-web.glb",
    "2026/09/3-Texture_web.webp": "kennel-3-texture.webp",
    "2019/01/image.png": "snaps-format-logo-snap.png",
    "2019/01/image-2.png": "snaps-format-logo-appimage.png",
    "2026/10/image-1-edited.png": "snaps-format-logo-flatpak.png",
    "2020/01/image.png": "pixel-pal-part1-upscaled-icon.png",
    "2026/11/profile-edited.jpg": "profile-edited.jpg",
}

# ---------------------------------------------------------------------------
# Minimal DOM
# ---------------------------------------------------------------------------
VOID = {
    "img",
    "br",
    "hr",
    "meta",
    "link",
    "input",
    "source",
    "path",
    "area",
    "base",
    "col",
    "embed",
    "track",
    "wbr",
}


class Node:
    __slots__ = ("attrs", "children", "tag")

    def __init__(self, tag, attrs=None):
        self.tag = tag
        self.attrs = attrs or {}
        self.children = []

    def text(self):
        out = []
        for c in self.children:
            out.append(c.text() if isinstance(c, Node) else c)
        return "".join(out)

    def find(self, tag):
        for c in self.children:
            if isinstance(c, Node):
                if c.tag == tag:
                    return c
                r = c.find(tag)
                if r is not None:
                    return r
        return None

    def find_direct(self, tag):
        for c in self.children:
            if isinstance(c, Node) and c.tag == tag:
                return c
        return None

    def has_descendant(self, tag):
        return self.find(tag) is not None


class Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root")
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        n = Node(tag, dict(attrs))
        self.stack[-1].children.append(n)
        if tag not in VOID:
            self.stack.append(n)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].children.append(Node(tag, dict(attrs)))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def parse_html(s):
    p = Parser()
    p.feed(s)
    p.close()
    return p.root


# ---------------------------------------------------------------------------
# Media handling
# ---------------------------------------------------------------------------
_media_map = {}  # uploads URL -> local basename
_hashes = {}  # sha1 -> basename (for existing + downloaded files)


def _hash_file(path):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _index_existing():
    for d in (IMAGES, PDFS):
        if os.path.isdir(d):
            for fn in os.listdir(d):
                p = os.path.join(d, fn)
                if os.path.isfile(p):
                    _hashes.setdefault(_hash_file(p), fn)


def _download(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "wp-import/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
        f.write(r.read())


def _full_size_url(url):
    """Strip -WxH scaling suffixes from image URLs to get the original."""
    m = re.match(r"^(.*/)([^/]+)-(\d+x\d+)(\.[a-zA-Z0-9]+)$", url)
    if m and m.group(4).lower() in (".png", ".jpg", ".jpeg", ".webp", ".gif"):
        candidate = m.group(1) + m.group(2) + m.group(4)
        try:
            req = urllib.request.Request(
                candidate, method="HEAD", headers={"User-Agent": "wp-import/1.0"}
            )
            urllib.request.urlopen(req, timeout=30).close()
            return candidate
        except urllib.error.URLError:
            # the unscaled variant does not exist: keep the original URL
            pass
    return url


def media_local_name(url, dry_run=False):
    """Map an uploads URL to a local file name under content/images/."""
    if url in _media_map:
        return _media_map[url]
    url = _full_size_url(url)
    suffix = url[len(UPLOADS) :] if url.startswith(UPLOADS) else None
    if suffix is None:
        raise ValueError(f"not an uploads URL: {url}")
    if suffix in _media_map:
        return _media_map[suffix]
    for k, v in MANUAL_MEDIA_NAMES.items():
        if url.endswith("/" + k) or url == UPLOADS + k:
            name = v
            break
    else:
        name = os.path.basename(url)
        name = re.sub(r"[^a-zA-Z0-9._-]", "-", name)
    dest = os.path.join(IMAGES, name)
    if not os.path.exists(dest):
        if dry_run:
            print(f"  [dry-run] would download {url} -> images/{name}")
        else:
            tmp = dest + ".part"
            _download(url, tmp)
            os.replace(tmp, dest)
            print(f"  downloaded {url.split('/')[-1]} -> images/{name}")
    digest = _hash_file(dest)
    existing = _hashes.get(digest)
    # identical content already tracked under another name: reuse it
    if existing and existing != name and os.path.exists(os.path.join(IMAGES, existing)):
        if not dry_run and dest != os.path.join(IMAGES, existing):
            os.remove(dest)
        name = existing
    _hashes[digest] = name
    _media_map[url] = name
    if suffix not in _media_map:
        _media_map[suffix] = name
    return name


def media_ref(url, fmt):
    """Reference to a downloaded media file, per target format."""
    name = media_local_name(url)
    if fmt == "md":
        return f"images/{name}"
    return f"{{filename}}/images/{name}"


def media_ref_abs(url):
    """Site-absolute reference (for raw HTML blocks)."""
    return f"/images/{media_local_name(url)}"


# ---------------------------------------------------------------------------
# Link rewriting
# ---------------------------------------------------------------------------
SLUG_TO_FILE = {}


def _build_slug_map():
    for pid, (path, _fmt) in POSTS.items():
        with open(os.path.join(CACHE, f"post-{pid}.json")) as f:
            slug = json.load(f)["slug"]
        SLUG_TO_FILE[slug] = path
    for pid, (path, _fmt, _keep) in PAGES.items():
        with open(os.path.join(CACHE, f"page-{pid}.json")) as f:
            slug = json.load(f)["slug"]
        SLUG_TO_FILE[slug] = path


def rewrite_href(href):
    """Return rewritten href, or None to unwrap the link (keep text only)."""
    if not href:
        return None
    if "wp-admin" in href:
        return None
    if href.startswith(UPLOADS):
        base = os.path.basename(href.split("?")[0])
        if os.path.exists(os.path.join(PDFS, base)):
            return "{filename}/pdfs/" + base
        return "/images/" + media_local_name(href)
    m = re.match(
        re.escape(BASE) + r"/(\d{4}/\d{2}/\d{2}/)?([a-z0-9-]+)/?(#[^\s]*)?$", href
    )
    if m:
        slug, anchor = m.group(2), m.group(3) or ""
        if slug in SLUG_TO_FILE:
            return "{filename}/" + SLUG_TO_FILE[slug] + anchor
        return "/" + slug + "/" + anchor
    m = re.match(re.escape(BASE) + r"/([a-z0-9-]+)\.html(#[^\s]*)?$", href)
    if m:
        slug, anchor = m.group(1), m.group(2) or ""
        if slug in SLUG_TO_FILE:
            return "{filename}/" + SLUG_TO_FILE[slug] + anchor
        return f"/{slug}.html{anchor}"
    if href.startswith(BASE + "/"):
        return href[len(BASE) :]
    return href


# ---------------------------------------------------------------------------
# Inline rendering
# ---------------------------------------------------------------------------
def esc_md(t):
    return (
        t.replace("\\", "\\\\")
        .replace("`", "\\`")
        .replace("*", "\\*")
        .replace("_", "\\_")
        .replace("[", "\\[")
        .replace("]", "\\]")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def md_inline(node):
    out = []
    for c in node.children:
        if isinstance(c, str):
            out.append(esc_md(c))
        else:
            t = c.tag
            if t in ("strong", "b"):
                out.append("**" + md_inline(c).strip() + "**")
            elif t in ("em", "i"):
                out.append("*" + md_inline(c).strip() + "*")
            elif t == "del":
                out.append("~~" + md_inline(c).strip() + "~~")
            elif t == "code":
                out.append("`" + c.text().strip() + "`")
            elif t == "a":
                text = md_inline(c).strip() or c.attrs.get("href", "")
                href = rewrite_href(c.attrs.get("href", ""))
                out.append(text if href is None else f"[{text}]({href})")
            elif t == "br":
                out.append("  \n")
            elif t == "img":
                src = c.attrs.get("src", "")
                if src.startswith(UPLOADS):
                    src = media_ref(src, "md")
                alt = c.attrs.get("alt", "")
                out.append(f"![{alt}]({src})")
            elif t in ("svg", "path", "script", "style", "button"):
                continue
            else:
                out.append(md_inline(c))
    return "".join(out)


def esc_rst(t):
    return t.replace("\\", "\\\\").replace("*", "\\*").replace("`", "\\`")


def _wrap(node):
    w = Node("span")
    w.children.append(node)
    return w


def _without_heading_anchors(node):
    """Drop WordPress's '¶' heading anchor links, keep the heading text."""
    w = Node("span")
    for c in node.children:
        if isinstance(c, Node) and c.tag == "a" and c.text().strip() == "¶":
            continue
        w.children.append(c)
    return w


def _coalesce_emphasis(children):
    """Merge runs like <em>a</em>text<em>b</em> into a single <em>atextb</em>.

    WordPress splits italic ranges across inline elements; re-joining them
    avoids invalid adjacent emphasis markers in rst (e.g. '*a-*b*').
    """
    out = []
    i = 0
    while i < len(children):
        c = children[i]
        if (
            isinstance(c, Node)
            and c.tag in ("em", "i", "strong", "b")
            and i + 2 < len(children)
            and isinstance(children[i + 1], str)
            and isinstance(children[i + 2], Node)
            and children[i + 2].tag == c.tag
        ):
            merged = Node(c.tag)
            merged.children = (
                list(c.children) + [children[i + 1]] + list(children[i + 2].children)
            )
            out.append(merged)
            i += 3
        else:
            out.append(c)
            i += 1
    return out


def rst_inline(node):
    out = []
    for c in _coalesce_emphasis(node.children):
        if isinstance(c, str):
            out.append(esc_rst(c))
        else:
            t = c.tag
            if t in ("strong", "b"):
                out.append("**" + rst_inline(c).strip() + "**")
            elif t in ("em", "i"):
                out.append("*" + rst_inline(c).strip() + "*")
            elif t == "del":
                out.append(rst_inline(c))
            elif t == "code":
                out.append("``" + c.text().strip() + "``")
            elif t == "a":
                text = rst_inline(c).strip()
                href = rewrite_href(c.attrs.get("href", ""))
                if href is None:
                    out.append(text)
                elif text == href or not text:
                    out.append(
                        href
                        if href.startswith(("http", "/"))
                        else f"`{href} <{href}>`_"
                    )
                else:
                    out.append(f"`{text} <{href}>`_")
            elif t == "br":
                out.append("\n")
            elif t == "img":
                out.append(
                    c.attrs.get("alt", "") or "image"
                )  # block-level handled elsewhere
            elif t in ("svg", "path", "script", "style", "button"):
                continue
            else:
                out.append(rst_inline(c))
    return "".join(out)


# ---------------------------------------------------------------------------
# Block rendering (markdown)
# ---------------------------------------------------------------------------
class MdRenderer:
    def __init__(self):
        self.model_viewer_script_done = False

    def render(self, root):
        return self.blocks(root.children).strip() + "\n"

    def blocks(self, children):
        out = []
        for c in children:
            if isinstance(c, str):
                if c.strip():
                    out.append(esc_md(c.strip()) + "\n\n")
                continue
            t = c.tag
            if t == "p":
                txt = md_inline(c).strip()
                if txt:
                    out.append(txt + "\n\n")
            elif t in ("h1", "h2", "h3", "h4", "h5", "h6"):
                out.append(
                    "#" * int(t[1])
                    + " "
                    + md_inline(_without_heading_anchors(c)).strip()
                    + "\n\n"
                )
            elif t == "ul":
                out.append(self.md_list(c, ordered=False) + "\n\n")
            elif t == "ol":
                out.append(self.md_list(c, ordered=True) + "\n\n")
            elif t == "pre":
                code = c.find("code")
                text = code.text() if code is not None else c.text()
                lang = ""
                m = re.search(r"language-([a-zA-Z0-9]+)", c.attrs.get("class", ""))
                if m:
                    lang = m.group(1)
                fence = "~~~" if "```" in text else "```"
                out.append(f"{fence}{lang}\n{text.strip(chr(10))}\n{fence}\n\n")
            elif t == "blockquote":
                inner = self.blocks(c.children).strip()
                out.append(
                    "\n".join("> " + ln if ln else ">" for ln in inner.split("\n"))
                    + "\n\n"
                )
            elif t == "figure":
                out.append(self.md_figure(c) + "\n")
            elif t == "model-viewer":
                out.append(self.md_model_viewer(c) + "\n")
            elif t == "video":
                out.append(self.md_video(c) + "\n")
            elif t == "img":
                src = c.attrs.get("src", "")
                if src.startswith(UPLOADS):
                    src = media_ref(src, "md")
                out.append(f"![{c.attrs.get('alt', '')}]({src})\n\n")
            elif t == "table":
                out.append(self.md_table(c) + "\n")
            elif t == "hr":
                out.append("---\n\n")
            elif t in ("div", "section", "main", "article", "form"):
                out.append(self.blocks(c.children))
            elif t in ("script", "style", "svg", "noscript", "iframe", "object"):
                continue
            else:
                inner = md_inline(_wrap(c)).strip()
                if inner:
                    out.append(inner + "\n\n")
        return "".join(out)

    def md_list(self, node, ordered, depth=0):
        lines = []
        i = 1
        for c in node.children:
            if not isinstance(c, Node) or c.tag != "li":
                continue
            sub = []
            nested = []
            for ch in c.children:
                if isinstance(ch, Node) and ch.tag in ("ul", "ol"):
                    nested.append(ch)
                elif isinstance(ch, Node) and ch.tag == "p":
                    sub.append(md_inline(ch).strip())
                elif isinstance(ch, str):
                    if ch.strip():
                        sub.append(esc_md(ch.strip()))
                else:
                    wrap = Node("span")
                    wrap.children.append(ch)
                    s = md_inline(wrap).strip()
                    if s:
                        sub.append(s)
            marker = f"{i}. " if ordered else "- "
            first = marker + (" ".join(sub))
            lines.append("  " * depth + first)
            for n in nested:
                lines.append(self.md_list(n, ordered=(n.tag == "ol"), depth=depth + 1))
            i += 1
        return "\n".join(lines)

    def md_figure(self, fig):
        img = fig.find_direct("img")
        video = fig.find_direct("video")
        mv = fig.find_direct("model-viewer")
        cap = fig.find_direct("figcaption")
        caption = md_inline(cap).strip() if cap is not None else ""
        if img is not None:
            src = img.attrs.get("src", "")
            if src.startswith(UPLOADS):
                src = media_ref(src, "md")
            alt = img.attrs.get("alt", "")
            s = f"![{alt}]({src})"
            if caption:
                s += f"\n\n*{caption}*"
            return s + "\n"
        if video is not None:
            return self.md_video(video) + "\n"
        if mv is not None:
            return self.md_model_viewer(mv) + "\n"
        inner = self.blocks(fig.children).strip()
        return inner + "\n" if inner else ""

    def md_video(self, video):
        src = video.attrs.get("src", "")
        if src.startswith(UPLOADS):
            src = media_ref_abs(src)
        attrs = f' controls src="{src}"'
        poster = video.attrs.get("poster", "")
        if poster.startswith(UPLOADS):
            attrs += f' poster="{media_ref_abs(poster)}"'
        return f"<video{attrs}></video>"

    def md_model_viewer(self, mv):
        src = mv.attrs.get("src", "")
        if src.startswith(UPLOADS):
            src = media_ref_abs(src)
        script = ""
        if not self.model_viewer_script_done:
            script = (
                '<script type="module" '
                'src="https://cdn.jsdelivr.net/npm/@google/model-viewer@3.5.0/dist/model-viewer.min.js">'
                "</script>\n\n"
            )
            self.model_viewer_script_done = True
        return (
            script + f'<model-viewer src="{src}" alt="{mv.attrs.get("alt", "")}" '
            'camera-controls auto-rotate style="width: 100%; height: 350px;"></model-viewer>'
        )

    def md_table(self, table):
        rows = []
        for tr in table.children:
            if not isinstance(tr, Node):
                continue
            tag = tr.tag
            if tag == "thead" or tag == "tbody":
                for r in tr.children:
                    if isinstance(r, Node) and r.tag == "tr":
                        rows.append(r)
            elif tag == "tr":
                rows.append(tr)
        if not rows:
            return ""

        def cells(tr):
            out = []
            for c in tr.children:
                if isinstance(c, Node) and c.tag in ("td", "th"):
                    out.append(
                        md_inline(c).strip().replace("|", "\\|").replace("\n", " ")
                    )
            return out

        data = [cells(r) for r in rows]
        width = max(len(r) for r in data)
        data = [r + [""] * (width - len(r)) for r in data]
        header, body = data[0], data[1:]
        lines = [
            "| " + " | ".join(header) + " |",
            "| " + " | ".join(["---"] * width) + " |",
        ]
        for r in body:
            lines.append("| " + " | ".join(r) + " |")
        return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Block rendering (rst)
# ---------------------------------------------------------------------------
RST_UNDERLINE = {"h1": "#", "h2": "=", "h3": "-", "h4": "~", "h5": "^", "h6": '"'}

_KEEP_ATTRS = {
    "a": ("href",),
    "img": ("src", "alt", "width", "height"),
    "video": ("src", "controls", "poster"),
}


def _table_to_html(node):
    """Serialize a table subtree back to HTML, rewriting media URLs."""
    if isinstance(node, str):
        return html.escape(node, quote=False)
    keep = _KEEP_ATTRS.get(node.tag, ())
    attrs = ""
    for k in keep:
        v = node.attrs.get(k)
        if v is None:
            continue
        if (
            k in ("src", "href", "poster")
            and isinstance(v, str)
            and v.startswith(UPLOADS)
        ):
            v = "/images/" + media_local_name(v)
        attrs += f' {k}="{html.escape(v, quote=True)}"'
    inner = "".join(_table_to_html(c) for c in node.children)
    if node.tag in VOID:
        return f"<{node.tag}{attrs}/>"
    return f"<{node.tag}{attrs}>{inner}</{node.tag}>"


class RstRenderer:
    def __init__(self):
        self.model_viewer_script_done = False

    def render(self, root):
        return self.blocks(root.children).strip() + "\n"

    def blocks(self, children):
        out = []
        for c in children:
            if isinstance(c, str):
                if c.strip():
                    out.append(esc_rst(c.strip()) + "\n\n")
                continue
            t = c.tag
            if t == "p":
                txt = rst_inline(c).strip()
                if txt:
                    out.append(txt + "\n\n")
            elif t in RST_UNDERLINE:
                txt = rst_inline(_without_heading_anchors(c)).strip()
                u = RST_UNDERLINE[t]
                out.append(txt + "\n" + u * max(len(txt), 3) + "\n\n")
            elif t == "ul":
                out.append(self.rst_list(c, ordered=False) + "\n\n")
            elif t == "ol":
                out.append(self.rst_list(c, ordered=True) + "\n\n")
            elif t == "pre":
                code = c.find("code")
                text = (code.text() if code is not None else c.text()).strip("\n")
                out.append(
                    "::\n\n"
                    + "\n".join(
                        "   " + ln if ln.strip() else "" for ln in text.split("\n")
                    )
                    + "\n\n"
                )
            elif t == "blockquote":
                inner = self.blocks(c.children).strip()
                out.append(
                    "\n".join(
                        "    " + ln if ln.strip() else "" for ln in inner.split("\n")
                    )
                    + "\n\n"
                )
            elif t == "figure":
                out.append(self.rst_figure(c) + "\n")
            elif t == "model-viewer":
                out.append(self.rst_model_viewer(c) + "\n")
            elif t == "video":
                out.append(self.rst_video(c) + "\n")
            elif t == "img":
                src = c.attrs.get("src", "")
                if src.startswith(UPLOADS):
                    src = media_ref(src, "rst")
                s = f".. figure:: {src}\n"
                if c.attrs.get("alt"):
                    s += f"   :alt: {c.attrs['alt']}\n"
                out.append(s + "\n")
            elif t == "table":
                out.append(self.rst_table(c) + "\n")
            elif t == "hr":
                out.append("----\n\n")
            elif t in ("div", "section", "main", "article", "form"):
                out.append(self.blocks(c.children))
            elif t in ("script", "style", "svg", "noscript", "iframe", "object"):
                continue
            else:
                inner = rst_inline(_wrap(c)).strip()
                if inner:
                    out.append(inner + "\n\n")
        return "".join(out)

    def rst_list(self, node, ordered, depth=0):
        lines = []
        for c in node.children:
            if not isinstance(c, Node) or c.tag != "li":
                continue
            sub, nested = [], []
            for ch in c.children:
                if isinstance(ch, Node) and ch.tag in ("ul", "ol"):
                    nested.append(ch)
                elif isinstance(ch, Node) and ch.tag == "p":
                    sub.append(rst_inline(ch).strip())
                elif isinstance(ch, str):
                    if ch.strip():
                        sub.append(esc_rst(ch.strip()))
                else:
                    wrap = Node("span")
                    wrap.children.append(ch)
                    s = rst_inline(wrap).strip()
                    if s:
                        sub.append(s)
            marker = "#. " if ordered else "* "
            lines.append("  " * depth + marker + " ".join(sub))
            for n in nested:
                lines.append(self.rst_list(n, ordered=(n.tag == "ol"), depth=depth + 1))
        return "\n".join(lines)

    def rst_figure(self, fig):
        img = fig.find_direct("img")
        video = fig.find_direct("video")
        mv = fig.find_direct("model-viewer")
        cap = fig.find_direct("figcaption")
        caption = rst_inline(cap).strip() if cap is not None else ""
        if img is not None:
            src = img.attrs.get("src", "")
            if src.startswith(UPLOADS):
                src = media_ref(src, "rst")
            alt = img.attrs.get("alt", "")
            s = f".. figure:: {src}\n"
            if alt:
                s += f"   :alt: {alt}\n"
            if caption:
                s += "\n   " + caption + "\n"
            return s
        if video is not None:
            return self.rst_video(video) + "\n"
        if mv is not None:
            return self.rst_model_viewer(mv) + "\n"
        inner = self.blocks(fig.children).strip()
        return inner + "\n" if inner else ""

    def rst_video(self, video):
        src = video.attrs.get("src", "")
        if src.startswith(UPLOADS):
            src = media_ref_abs(src)
        return f'.. raw:: html\n\n   <video controls src="{src}"></video>'

    def rst_model_viewer(self, mv):
        src = mv.attrs.get("src", "")
        if src.startswith(UPLOADS):
            src = media_ref_abs(src)
        script = ""
        if not self.model_viewer_script_done:
            script = (
                '.. raw:: html\n\n   <script type="module" '
                'src="https://cdn.jsdelivr.net/npm/@google/model-viewer@3.5.0/dist/model-viewer.min.js">'
                "</script>\n\n"
            )
            self.model_viewer_script_done = True
        return (
            script
            + '.. raw:: html\n\n   <model-viewer src="{src}" alt="{alt}" camera-controls '
            'auto-rotate style="width: 100%; height: 350px;"></model-viewer>'.format(
                src=src, alt=mv.attrs.get("alt", "")
            )
        )

    def rst_table(self, table):
        rows = []
        for part in table.children:
            if isinstance(part, Node) and part.tag in ("thead", "tbody"):
                rows.extend(
                    r for r in part.children if isinstance(r, Node) and r.tag == "tr"
                )
            elif isinstance(part, Node) and part.tag == "tr":
                rows.append(part)
        if table.has_descendant("img"):
            # image tables cannot be expressed as list-table: keep raw HTML
            return (
                ".. raw:: html\n\n"
                + "\n".join("   " + ln for ln in _table_to_html(table).split("\n"))
                + "\n"
            )

        def cells(tr):
            return [
                rst_inline(c).strip().replace("\n", " ")
                for c in tr.children
                if isinstance(c, Node) and c.tag in ("td", "th")
            ]

        data = [cells(r) for r in rows if cells(r)]
        if not data:
            return ""
        lines = [".. list-table::", "   :header-rows: 1", ""]
        for r in data:
            lines.append("   * - " + "\n     - ".join(r))
        return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Existing repo metadata
# ---------------------------------------------------------------------------
def read_md_meta(path):
    meta = {}
    last = None
    with open(path) as f:
        for ln in f:
            if not ln.strip():
                break
            m = re.match(r"^([A-Za-z]+):\s*(.*)$", ln.rstrip("\n"))
            if m:
                meta[m.group(1)] = m.group(2).strip()
                last = m.group(1)
            elif last and ln[:1] in (" ", "\t"):
                meta[last] += " " + ln.strip()
    return meta


def read_rst_meta(path):
    with open(path) as f:
        text = f.read()
    lines = text.split("\n")
    title = lines[0].strip() if lines else ""
    meta = {"title": title}
    for ln in lines[1:8]:
        m = re.match(r"^:([a-z]+):\s*(.*)$", ln)
        if m:
            meta[m.group(1)] = m.group(2).strip()
        elif ln.strip() and not re.match(r"^[-=#~^\"]+$", ln.strip()):
            break
    return meta


def load_json(name):
    with open(os.path.join(CACHE, name)) as f:
        return json.load(f)


def wp_dt(iso):
    # 2026-11-10T15:01:46 -> 2026-11-10 15:01
    return re.sub(r"T(\d{2}:\d{2}):\d{2}$", r" \1", iso)


# ---------------------------------------------------------------------------
# File generation
# ---------------------------------------------------------------------------
def clean_title(t):
    return html.unescape(re.sub(r"<[^>]+>", "", t)).strip()


def gen_post(pid, path, fmt, dry_run):
    wp = load_json(f"post-{pid}.json")
    cats = {c["id"]: c["name"] for c in load_json("categories.json")}
    tags = {t["id"]: t["name"] for t in load_json("tags.json")}
    wp_cats = [cats.get(c, str(c)) for c in wp["categories"]]
    wp_tags = [tags.get(t, str(t)) for t in wp["tags"]]
    title = clean_title(wp["title"]["rendered"])
    slug = wp["slug"]
    modified = wp_dt(wp["modified"])
    full = os.path.join(CONTENT, path)
    existing = os.path.exists(full)

    if fmt == "md":
        old = read_md_meta(full) if existing else {}
        date = old.get("Date") or wp_dt(wp["date"])
        category = old.get("Category") or next(
            (c for c in wp_cats if c != "Uncategorized"), ""
        )
        old_tags = [t.strip() for t in old.get("Tags", "").split(",") if t.strip()]
        seen = {t.lower() for t in old_tags}
        merged = old_tags + [
            t for t in wp_tags if t.lower() not in seen and not seen.add(t.lower())
        ]
        header = [f"Title: {title}", f"Date: {date}", f"Modified: {modified}"]
        if category:
            header.append(f"Category: {category}")
        if merged:
            header.append("Tags: " + ", ".join(merged))
        header += [f"Slug: {slug}", "Authors: Michal Parusinski"]
        if old.get("Summary"):
            header.append("Summary: " + old["Summary"])
        header.append("Status: published")
        body = MdRenderer().render(parse_html(wp["content"]["rendered"]))
        text = "\n".join(header) + "\n\n" + body
    else:
        old = read_rst_meta(full) if existing else {}
        date = old.get("date") or wp_dt(wp["date"])
        category = old.get("category") or next(
            (c for c in wp_cats if c != "Uncategorized"), ""
        )
        fields = [
            f":date: {date}",
            f":modified: {modified}",
            ":author: Michal Parusinski",
        ]
        if category:
            fields.append(f":category: {category}")
        fields += [f":slug: {slug}", ":status: published"]
        body = RstRenderer().render(parse_html(wp["content"]["rendered"]))
        # drop a leading h1 that duplicates the title
        body = (
            re.sub(r"^.+\n#+\n\n", "", body, count=1)
            if body.startswith(title)
            else body
        )
        text = (
            title
            + "\n"
            + "#" * max(len(title), 3)
            + "\n"
            + "\n".join(fields)
            + "\n\n"
            + body
        )
    return full, text


def gen_page(pid, path, fmt, keep_repo_title, dry_run):
    wp = load_json(f"page-{pid}.json")
    title = clean_title(wp["title"]["rendered"])
    slug = wp["slug"]
    full = os.path.join(CONTENT, path)
    if keep_repo_title and os.path.exists(full):
        title = read_rst_meta(full).get("title", title)
    if fmt == "rst":
        old = read_rst_meta(full) if os.path.exists(full) else {}
        date = old.get("date") or wp_dt(wp["date"])
        # use the WordPress slug for URL consistency with the WP site
        fields = [
            f":date: {date}",
            f":modified: {wp_dt(wp['modified'])}",
            ":author: Michal Parusinski",
            f":slug: {slug}",
            ":status: published",
        ]
        body = RstRenderer().render(parse_html(wp["content"]["rendered"]))
        body = (
            re.sub(r"^.+\n[=]+\n\n", "", body, count=1)
            if body.startswith(title)
            else body
        )
        text = (
            title
            + "\n"
            + "#" * max(len(title), 3)
            + "\n"
            + "\n".join(fields)
            + "\n\n"
            + body
        )
    else:
        date = wp_dt(wp["date"])
        header = [
            f"Title: {title}",
            f"Date: {date}",
            f"Modified: {wp_dt(wp['modified'])}",
            f"Slug: {slug}",
            "Authors: Michal Parusinski",
            "Status: published",
            f"save_as: pages/{os.path.basename(path)}",
        ]
        body = MdRenderer().render(parse_html(wp["content"]["rendered"]))
        text = "\n".join(header) + "\n\n" + body
    return full, text


def main():
    dry = "--dry-run" in sys.argv
    _build_slug_map()
    _index_existing()
    targets = [(pid, v[0], v[1], "post") for pid, v in POSTS.items()]
    targets += [(pid, v[0], v[1], "page") for pid, v in PAGES.items()]
    for pid, path, fmt, kind in targets:
        if kind == "post":
            full, text = gen_post(pid, path, fmt, dry)
        else:
            full, text = gen_page(pid, path, fmt, PAGES[pid][2], dry)
        status = "would write" if dry else "writing"
        print(f"{status}: {path} ({len(text.splitlines())} lines)")
        if not dry:
            with open(full, "w") as f:
                f.write(text)
    print("done.")


if __name__ == "__main__":
    main()
