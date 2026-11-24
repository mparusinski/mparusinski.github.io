#!/usr/bin/env python3
"""Check that images in Pelican content files have alt text.

Covers, in Markdown (.md) and reStructuredText (.rst) files:

- Markdown inline images ``![alt](src)`` and reference images ``![alt][ref]``
  with empty alt text
- Raw HTML ``<img>`` tags missing the ``alt`` attribute or with an empty
  ``alt``, unless the tag is hidden from assistive technology with
  ``aria-hidden="true"`` (same exemption as markdownlint MD045)
- RST ``.. image::`` / ``.. figure::`` directives without a non-empty
  ``:alt:`` option

Usage: check_alt_text.py FILE [FILE ...]

Prints ``file:line: message`` for every violation and exits 1 if any are
found, 0 otherwise. Designed to run as a pre-commit hook.
"""

import re
import sys

# Markdown image syntax (after fenced code blocks are stripped).
MD_IMG_INLINE = re.compile(r"!\[([^\]]*)\]\([^)\s]*\)")
MD_IMG_REF = re.compile(r"!\[([^\]]*)\]\[[^\]]*\]")

# Raw HTML <img> tag, possibly spanning multiple lines.
IMG_TAG = re.compile(r"<img\b[^>]*>", re.IGNORECASE | re.DOTALL)
ATTR = re.compile(r"([a-zA-Z][\w-]*)\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s>]+))")

# Fenced code blocks in Markdown (``` or ~~~).
MD_FENCE = re.compile(r"^(```|~~~).*?^\1\s*$", re.MULTILINE | re.DOTALL)

# RST directives.
RST_IMAGE_DIRECTIVE = re.compile(r"^(\s*)\.\.\s+(image|figure)::\s*(\S+)", re.MULTILINE)
RST_CODE_DIRECTIVE = re.compile(
    r"^(\s*)\.\.\s+(code-block|code|sourcecode)::", re.MULTILINE
)
RST_ALT_OPTION = re.compile(r"^\s*:alt:\s*(\S.*)$", re.MULTILINE)


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def img_tag_violation(tag):
    """Return a message if the <img> tag lacks usable alt text, else None."""
    attrs = {}
    for m in ATTR.finditer(tag):
        name = m.group(1).lower()
        value = (
            m.group(2)
            if m.group(2) is not None
            else (m.group(3) if m.group(3) is not None else m.group(4))
        )
        attrs[name] = value
    if attrs.get("aria-hidden", "").lower() == "true":
        return None
    alt = attrs.get("alt")
    if alt is None:
        return "<img> tag is missing the alt attribute"
    if not alt.strip():
        return (
            "<img> tag has an empty alt attribute "
            '(alt="" is only for decorative images, add a description)'
        )
    return None


def check_markdown(text, path, violations):
    # Ignore fenced code blocks: examples there are not rendered images.
    # Blank out the block while preserving length so match offsets (and
    # therefore line numbers) stay valid in the original text.
    body = MD_FENCE.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)
    for pattern, kind in (
        (MD_IMG_INLINE, "inline image"),
        (MD_IMG_REF, "reference image"),
    ):
        for m in pattern.finditer(body):
            if not m.group(1).strip():
                violations.append(
                    (
                        path,
                        line_of(text, m.start()),
                        f"Markdown {kind} ![]() has empty alt text",
                    )
                )
    check_img_tags(body, path, violations)


def check_img_tags(text, path, violations):
    for m in IMG_TAG.finditer(text):
        message = img_tag_violation(m.group(0))
        if message:
            violations.append((path, line_of(text, m.start()), message))


def check_rst(text, path, violations):
    # Line offsets of code-block directive bodies, to skip them.
    skip_ranges = []
    for m in RST_CODE_DIRECTIVE.finditer(text):
        indent = len(m.group(1))
        start = m.end()
        pos = start
        while pos < len(text):
            nl = text.find("\n", pos)
            line_end = len(text) if nl == -1 else nl
            line = text[pos:line_end]
            if line.strip() and (len(line) - len(line.lstrip())) <= indent:
                break
            pos = line_end + 1
        skip_ranges.append((start, pos))

    def in_skip(pos):
        return any(s <= pos < e for s, e in skip_ranges)

    for m in RST_IMAGE_DIRECTIVE.finditer(text):
        indent = len(m.group(1))
        directive, target = m.group(2), m.group(3)
        # Collect the directive body (more-indented lines) and look for :alt:.
        pos = m.end()
        body = []
        while pos < len(text):
            nl = text.find("\n", pos)
            line_end = len(text) if nl == -1 else nl
            line = text[pos:line_end]
            if line.strip() and (len(line) - len(line.lstrip())) <= indent:
                break
            body.append(line)
            pos = line_end + 1
        alt_match = RST_ALT_OPTION.search("\n".join(body))
        if not alt_match:
            violations.append(
                (
                    path,
                    line_of(text, m.start()),
                    f"RST .. {directive}:: {target} has no :alt: option",
                )
            )

    # <img> tags outside code blocks:
    for m in IMG_TAG.finditer(text):
        if in_skip(m.start()):
            continue
        message = img_tag_violation(m.group(0))
        if message:
            violations.append((path, line_of(text, m.start()), message))


def check_file(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    violations = []
    if path.endswith(".md"):
        check_markdown(text, path, violations)
    elif path.endswith(".rst"):
        check_rst(text, path, violations)
    return violations


def main(argv):
    all_violations = []
    for path in argv:
        all_violations.extend(check_file(path))
    for path, line, message in all_violations:
        print(f"{path}:{line}: {message}")
    if all_violations:
        print(f"\n{len(all_violations)} image(s) without alt text found.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
