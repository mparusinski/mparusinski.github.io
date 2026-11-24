# TODO

## Media accessibility audit (2026-11-24)

Audited all media in `content/` plus a fresh Pelican build with the Flex theme
(105 HTML pages, 126 `<img>` tags). All 21 files in `content/images/` are
referenced in the built HTML. Content images are already guarded by the
pre-commit hooks from commit `270e6ec` (`markdownlint` MD045 on `content/*.md`,
`tools/check_alt_text.py` on `content/*.{md,rst}`) — the items below are what
those source-level hooks cannot reach.

### Pending

- [ ] **Sidebar logo has empty alt on every page** — `profile.jpg` renders as
  `<img … alt="" title="">` on all ~50 pages because the Flex theme template
  (`templates/partial/sidebar.html`) uses `alt="{{ SITETITLE }}"`, but
  `pelicanconf.py` only defines `SITENAME`, never `SITETITLE`. The logo sits in
  a link to the home page, so it should have alt text.
  Fix: add `SITETITLE = SITENAME` to `pelicanconf.py`.
- [ ] **5 videos without poster or captions** —
  `content/a-kennel-in-blender.md:20,24,42,46,50` (`<video controls src=…>`).
  The adjacent prose describes each clip, which is a valid text alternative
  while the clips are silent. Add a `poster` frame and an `aria-label`/`title`
  per `<video>`; add `<track kind="captions">` if any clip has audio
  (WCAG 1.2.2).
- [ ] **3D model alt is a filename** — `content/a-kennel-in-blender.md:58`
  (`<model-viewer src="/images/kennel2-web.glb" alt="Kennel2_web" …>`).
  Replace with a real description, e.g. "Interactive 3D model of the dog
  kennel".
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

- [x] Pre-commit hooks for image alt text in content (commit `270e6ec`):
  `markdownlint` with only MD045 enabled on `content/*.md`, plus the custom
  `check-alt-text` hook (`tools/check_alt_text.py`) for raw `<img>` tags and
  RST `.. image::` / `.. figure::` directives in `content/*.{md,rst}`.
- [x] Fixed the 4 empty-alt images those hooks flagged: the
  `pelican-flake-static-website.png` screenshot and the three
  snap/flatpak/appimage logos.
- [x] All other `<img>` in the fresh build have non-empty alt (Pixel Pal table
  images, augmentation figures, `profile-edited.jpg`, external EGC photo, …).
