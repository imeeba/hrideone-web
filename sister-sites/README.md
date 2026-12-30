# ONE7AI and TEN X without Elementor

The same standard as new.hrideone.com (docs/CLEAN-BLOCKS.md): block themes, core blocks first, one style sheet per
component, no Elementor class or wrapper, every page compared picture by picture with the live site.
Nothing in this folder is deployed by the GitHub workflow.

- `shared/` base style, script, functions and cookie banner of both themes: edit here, then `scripts/build.sh`
- `themes/one7ai`, `themes/tenx` the block themes; `plugins/hri-blocks` the few blocks of our own (svg, flip, option,
  switch, canvas, video, calendar, years, frame, toggle, form) and the draft import
- `scripts/one7ai.py`, `scripts/tenx.py` write the pages in `content/` from the frozen live markup
- `scripts/local.sh`, `put.sh`, `seed-tenx.py` a local copy; `scripts/parity/specs/one7.json`, `tx-home.json`, `tx-pages.json`

## Drafts on the real sites (30 Dec 2026)

`mu-plugins/hri-draft-mode.php` shows the block site to a signed-in administrator who switches it on in the admin bar
("ดูฉบับร่างแบบบล็อก"). Visitors keep the Elementor site. The theme and the plugin are installed but not active.
In draft mode nothing published can be changed; edits go to the drafts, or to the kept blocks (meta `_hri_blocks`)
of an article or activity. The drafts cannot be published by mistake.

| | ONE7AI | TEN X |
|---|---|---|
| draft pages | home 72 (for 7) | news 7754, alumni 7755, gallery 7756, home 7757, thank-you 7758, TRI 7759, yearbook 7760 |
| kept blocks | – | 2 articles, 63 activities |

TEN X: Cloudflare refuses zip uploads through wp-admin; install files through the DirectAdmin file manager.

## Differences from live (to be accepted)

1. Lightbox of the photo galleries is the one of WordPress, not Elementor's.
2. Names under portraits are picture captions, not headings.
3. TEN X logo in the footer is drawn from a slightly different file size (0.3 px).
4. TEN X "Class 1" (page 1099, password protected) is not rebuilt.

## Going live (only when Jimmi says so)

1. Back up. Turn on a maintenance moment of a few minutes.
2. Copy each draft's content and template into the published page (`_hri_for`), and `_hri_blocks` into post_content.
3. Activate the theme and hri-blocks; delete mu-plugins/hri-draft-mode.php; deactivate Elementor, Elementor Pro, Hello Plus.
4. TEN X: move Google Tag Manager and Facebook Pixel out of Elementor's Custom Code first (they stop with Elementor);
   set `HRI_FORM_WEBHOOK` in wp-config.php to the make.com address of the live form.
5. TEN X Class 1: rebuild or keep offline, its old content would show without its design.
6. One test submission per form, sent to Jimmi only; clear caches; compare with the baselines again.
