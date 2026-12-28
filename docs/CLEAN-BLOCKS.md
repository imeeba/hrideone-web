# Clean blocks: how a page moves from "faithful copy" to best-practice blocks

Status: **prototype** (27 Dec 2026) on one template, the In-House course page. The rest of the site is still
the faithful copy made by `scripts/convert/` (live DOM re-wrapped in Group blocks, one CSS file per page).
Nothing here changes those pages.

The method is the Refactoring and Visual parity playbooks of pstack (github.com/cursor/plugins, folder
`pstack`): the look is pinned first, then the structure changes underneath it.

## The agreement (decided with Jimmi, 27 Dec 2026)

1. **The pin**: the live site's look as of 27 Dec 2026. It must not move. Later changes on live are separate
   design work, never mixed into this.
2. **The target**: clean blocks. A page is clean when all of these hold:
   - no Elementor class or wrapper in the content;
   - design values (colours, type, spacing) come from `theme.json` or the component stylesheet, never from
     per-page CSS;
   - core blocks first; repeated sections are patterns or template parts;
   - one stylesheet per component or template, shared by every page that uses it;
   - an editor changes words, pictures and links, and cannot move the layout (`templateLock: contentOnly`);
   - no invalid block, and the editor shows the page close to the front end;
   - Group blocks are at most 20% of a page's blocks, and every one has a role (a section, a card, a list).
   - Accepted limits: interactive parts are small blocks in `hri-core`; an infographic is one `hri/svg` block
     that is replaced as a whole.
3. **Unit of work**: a component, not a page. Shared primitives (button, card, icon, section heading, FAQ,
   form, header, footer) come first.
4. **Proof**: pictures, not opinions. Every section in every state (rest, hover, focus, open, flipped) at
   1440, 768 and 390 is compared with the frozen picture of the live page. Any differing pixel fails, unless
   it is on the written exception list that Jimmi approved.
5. **Every mismatch a person spots becomes a check first** (a state in the spec), then it is fixed.

## Tools (`scripts/parity/`)

| Tool | What it does |
| --- | --- |
| `shot.py <spec> <side> <out> <name>… [--width=N] [--images=<baseline>]` | Pictures of every section in every state of the spec. `--images` serves the candidate the exact picture files the baseline used, so a diff shows layout, not image resampling. |
| `idiff.py <baseline> <candidate> [names]` | Pixel comparison. Prints `ok`, `DIFF` (count, strongest difference, box), `SIZE` or `MISSING` per picture, writes side-by-side pictures to `/tmp/idiff`, exits 1 on any difference. |
| `rect.py <spec> <side> <name> <width> <root> <selector>…` | Boxes and computed styles of elements, to find *which* box moved when a picture differs. |
| `specs/<template>.json` | Sides (live, loc, stg), sections (selector on each side) and states (what to hover, click, focus). |
| `scripts/clean/course.py <slug>…` | Reads the content of a live course page and writes it as clean blocks, serialized by the WordPress editor itself (`content/pages/proto__<slug>.html`). |

The harness is deterministic: two captures of the live page give identical pictures (checked 27 Dec, 26 of 26).
So a difference is always a real difference.

Typical loop:

```
python3 scripts/clean/course.py b2b-selling-masterclass
wp eval "hri_import_page( 'proto__b2b-selling-masterclass', true );" --user=admin
python3 scripts/parity/shot.py course-inhouse loc /tmp/cand b2b-selling-masterclass --images=<baseline>
python3 scripts/parity/idiff.py <baseline> /tmp/cand b2b-selling-masterclass
```

## The In-House course template

- Template `page-course-inhouse` (`main.crs`), stylesheet `assets/css/course-inhouse.css`, behaviour
  `assets/js/course-inhouse.js`, enquiry dialog = pattern `hri/course-enquiry` in the template.
- Sections, all core blocks: hero and closing call = **Cover**; concept, problems, outcomes, reasons, FAQ,
  related = **Group** (`section`); FAQ rows = **Details**; buttons = **Buttons**; drawings = `hri/svg`;
  flip card = `hri/problem-card` (inner blocks: picture, heading, text, heading, text).
- What the server adds when the page is shown, so the editor only holds words: the arrow of a button with the
  style "arrow", the round mark of a FAQ row.
- What the script adds: reveal on scroll, the "read on" button, the flip switch, the open reason and the ring's
  centre, the dialog's close button, the floating button.

## Lessons (each cost a failed diff; do not relearn them)

1. **WordPress swaps straight quotes for curly ones** (`wptexturize`), also on the whole template output. Curly
   quotes are wider and move line breaks. These pages switch it off.
2. **The theme's upright Fraunces file is not the one live uses.** Live gets Google's file with the optical
   size axis; ours draws 17 to 23px headings lighter. The template loads the live file as "Fraunces Live".
   This affects every page of the site that sets a small heading in upright Fraunces.
3. **Core's reset rules can beat a component rule without anyone noticing** (`.wp-block-group > *` margins,
   Cover's overlay opacity, outline button border and padding). Check specificity against core, not only
   against our own files; staging runs a newer WordPress than the local test site.
4. **A box that is "placed" (position: relative) on live must be placed here too.** Chrome paints placed boxes
   in a separate pass on whole pixels; an SVG that is placed on one side only differs by one colour level
   over its whole area.
5. **A drawn mark must be a real element, not a CSS background**, to match an inline SVG pixel for pixel.
6. **Old widgets carry quirks that are part of the look**: the related-course picture is 1px wider than its
   card, shifted 1px and enlarged 1%; the dialog's cross sits right of the middle of its button; the ring
   sits in a box 10px taller than itself. They are written down in the stylesheet where they are copied.
7. **Do not cut animations short when measuring.** Let short ones end; end only long or endless ones.

8. **A background picture set to "cover" must repeat the way live's does.** `no-repeat` and `repeat` look the
   same, but when the box height is a fraction of a pixel Chrome scales them differently (2 colour levels over
   half the section). Core's cover block sets `no-repeat`; the template sets `repeat` back.
9. **The last pixel row of a shot can belong to the neighbour** when the section ends on a fraction of a pixel.
   That row showed that the footer under a live In-House course is `#0B1D26`, darker than on other pages.
10. **Check what gets the cursor when a dialog opens.** The first input was the hidden spam trap; live puts the
    cursor in the name field (and shows its focus ring).
11. **Placeholder text has its own colour rule** (live: the text colour at 60%), not seen by a style compare of
    the field itself.
12. **The form block has a plain mode** (`"plain":true`): same markup, class names start with `hri-f-`, none in
    the shape of the old page builder. Converted pages keep the old names until they are rebuilt.

13. **Right after a deploy the staging page cache (15 minutes) can serve old markup with the new stylesheet.**
    A capture taken in that window shows a broken dialog. Check the version in the page source first.
14. **To find where a difference comes from, swap parts between the two pages** (`SHOT_PRE`). The ring's edge
    pixels: our drawing put into the live page gives live's exact picture, and live's whole section with
    live's own rules put into our page gives the same 566 edge pixels as ours. So the drawing and the section
    are right and the cause is page-level; page height, footer height, clipping on wrappers and text-rendering
    were ruled out. Still open.

15. **Live is not pixel-repeatable.** Two captures of the same live page (28 Dec 2026, Conflict Management and
    Growth Mindset, nothing else running) differ in up to 0.25% of a section's pixels: Fraunces text is drawn
    a hair bolder on some page loads, per width, with equal computed styles and equal loaded font faces; drawings
    with endless motion (radar sweep, pulsing dot) are held a frame apart. So a diff of that size on a new page
    proves nothing either way. `idiff.py` counts such failures separately (same size, at most 0.3% of the
    pixels). Pages where live happened to load in its usual state match to the pixel (Strategic Selling,
    Time and Priority: every section at every width, apart from the listed exceptions).
16. **Never run anything else during a capture, and never edit the stylesheet while a local capture runs.**
17. **Pictures are matched by name, and WordPress renames copies.** A local upload can be called
    `photo-1536x1024-1-1024x683.webp` or `Asset-340-1-scaled.webp`; `shot.py` strips size, "scaled" and copy
    numbers until nothing is left, otherwise the local page keeps its own resize of the photo and a whole
    photo differs by a few colour levels.
18. **Motion written inside a drawing (SMIL `animateMotion`) never ends.** The sanitizer of `hri/svg` dropped
    the tag, so three courses lost their travelling dots; it is allowed now, and `shot.py` holds SMIL at its
    start on both sides.
19. **A course can lack a part.** Strategic Selling has no lead line in the concept section; the generator
    treats the lead as optional. Check every page of a template, not three.
20. **Semibold Fraunces labels inside an infographic use the optical-size file, medium ones do not** (measured,
    not explained).

## Exceptions (differences that are accepted; Jimmi approves this list)

Rule: an exception names the picture, the size of the difference and the reason. A difference that is not
on this list is a failure. Approved by Jimmi on 28 Dec 2026 ("ทำตามที่แนะนำเลย"):

| # | Where | Difference | Reason |
| --- | --- | --- | --- |
| 1 | Enquiry dialog, all widths | Live has reCAPTCHA rows (44 px taller on desktop, 64 px on a phone); every other row is equal | Staging has no reCAPTCHA (earlier decision) |
| 2 | Reasons ring, 1440 and 768 | About 570 edge pixels (0.04% of the picture) | Same drawing gives live's exact picture inside the live page; the cause is in the page around it and was not found after an hour |
| 3 | Outcomes, 390 | 12 pixels, 1 colour level, at line ends | Not visible |
| 4 | Related cards, 768 | Card corner pixels, up to 9 colour levels | Not visible |
| 5 | Related cards, all 15 pages | One look (picture fills the card) on every page | Live mixes two looks: 10 pages still use the old posts widget, which draws the picture 1 px off; one look is easier to keep |

## Round 1 result (In-House courses, 15 pages, 28 Dec 2026)

Staging `/courses/<slug>/` against the frozen live captures, 805 pictures: 570 identical; 134 on the exception
list (dialog 45, related cards 41, ring 38, outcomes on a phone 10); 87 no larger than live's own repeat noise;
14 above it, all looked at and not visible to the eye:

- Proactive Leadership, concept at three widths (6): the radar sweep is held a frame apart (up to 1.2%).
- Floating button on three pages (3): the whole button sits 1 px lower in the capture.
- High-Performance Leadership on a phone (3): live's bolder text state on that load, over more text (0.3 to 0.6%).
- B2B and Coaching, problem cards on a phone (2): live showed two sizes of one photo; the harness can serve one.

## Whole-site plan

After the prototype Jimmi said go (28 Dec 2026). Seven rounds, in this order: (1) In-House courses, 15 pages;
(2) shared components (footer, Fraunces, form, buttons, section heading, cards, FAQ, CTA band);
(3) Transformation Solutions + 4 Strategy pages; (4) In-House hub + sub pages, Japanese Concept, DO WA KEI;
(5) Home, About, Contact, Blog, Privacy; (6) Public Training hub, AHEAD, Next Director, Round Table, Lean,
New Manager; (7) Negotiation Mastery, Oxygen. Every round: freeze the live baseline first, build one
component at a time, image diff, report numbers before and after.
