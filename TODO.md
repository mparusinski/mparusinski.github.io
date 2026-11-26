# TODO

## Media accessibility audit (2026-11-24)

Audited all media in `content/` plus a fresh Pelican build with the Flex theme
(105 HTML pages, 126 `<img>` tags). All 21 files in `content/images/` are
referenced in the built HTML. Content images are already guarded by the
pre-commit hooks from commit `270e6ec` (`markdownlint` MD045 on `content/*.md`,
`tools/check_alt_text.py` on `content/*.{md,rst}`) — the items below are what
those source-level hooks cannot reach.

### Pending

- [ ] **Rewrite the privacy policy for a static site** —
  `content/pages/privacy-policy.rst` is currently the stock WordPress policy
  (comments, login cookies, password resets — none apply to this SSG blog) and
  was moved to `:status: draft` on 2026-11-26, so it is hidden but kept.
  Rewrite it to cover what actually applies: no accounts/comments/cookies on the
  site itself, embedded third-party content (e.g. the `<model-viewer>` CDN
  script), and the planned external analytics (probably Umami — disclose what
  it collects, cookie-less tracking, and the Umami privacy policy link), then
  set `:status: published` again. Note: the `"privacy-policy"` redirect in
  `pelicanconf.py` still points at `pages/privacy-policy.html`, which is now
  hidden — decide whether to keep or drop that redirect when reviving the page.
- [ ] **Theme-latent: `featured_image` img has no alt** — Flex
  `templates/index.html:39` renders `<img src="{{ article.featured_image }}">`
  with no `alt` attribute at all. Inactive today (no article sets
  `featured_image` metadata). Fix in a theme fork (see `PELICAN_THEME`) before
  relying on that metadata.

### Optional next layer

- [ ] Check the **built site** (`output/` or `./result`), not just sources, so
  theme markup is covered automatically: `html-validate` with `wcag/h37`,
  `area-alt`, `input-image-alt` (runs on files, no server), or
  `pa11y-ci` / `@axe-core/cli` (`image-alt` rule) against a locally served
  build — e.g. as another `checks` entry in `flake.nix`.

### Done

- [x] 5 videos in `content/a-kennel-in-blender.md` now wrapped in `<figure>`
  with a real `aria-label` and `<figcaption>` each (placeholders filled in),
  plus a download fallback inside `<video>`. Verified in a fresh build. The
  clips are video-only (VP9, no audio stream), so no captions track is
  required (WCAG 1.2.1 is covered by the figcaption); `poster` frames remain
  optional.
- [x] 3D model alt: `<model-viewer … alt="Web 3D viewer for Blender kennel
  model">` in `content/a-kennel-in-blender.md` (was `alt="Kennel2_web"`).
- [x] Sidebar logo alt text: added `SITETITLE = SITENAME` to `pelicanconf.py`
  (the Flex theme uses `{{ SITETITLE }}` for the logo's `alt`/`title`, and it
  was undefined, rendering `alt=""` on every page). Verified in a fresh build:
  `profile.jpg` now renders `alt="Michal Parusinski"` and no empty-alt `<img>`
  remains site-wide.
- [x] Pre-commit hooks for image alt text in content (commit `270e6ec`):
  `markdownlint` with only MD045 enabled on `content/*.md`, plus the custom
  `check-alt-text` hook (`tools/check_alt_text.py`) for raw `<img>` tags and
  RST `.. image::` / `.. figure::` directives in `content/*.{md,rst}`.
- [x] Fixed the 4 empty-alt images those hooks flagged: the
  `pelican-flake-static-website.png` screenshot and the three
  snap/flatpak/appimage logos.
- [x] All other `<img>` in the fresh build have non-empty alt (Pixel Pal table
  images, augmentation figures, `profile-edited.jpg`, external EGC photo, …).
