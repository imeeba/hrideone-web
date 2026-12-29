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

## The Strategy template (Transformation Solutions: Business, Technology, People, Culture)

- Template `page-strategy` (`main.ts`), behaviour `assets/js/strategy.js`, floating button and phone bar =
  pattern `hri/strategy-contact`. Generator `scripts/clean/strategy.py <slug>`; harness spec `strategy`
  (frozen live captures: project files `parity-baseline/strategy-2026-12-28/`, 139 pictures).
- Every page: hero (**Cover**), scope menu (`ts-ring` in a sticky holder), introduction, then its own middle
  sections, sibling cards, closing line. A middle section is a "figure" (dark, reacts to the scroll) or a
  "part"; each kind is one component with its own builder in the generator:
  Culture `cycle` + `steps`; Business `path` + `solution`; Technology `flow` + `chapter`;
  People `problems` (in the introduction), `converge`, `solution`, `index`, `powered`.
- A numbered item is the block `hri/step` ("ขั้นตอน"); its number is a CSS counter. Pictures that live draws as
  CSS backgrounds are **Cover** blocks with "repeated background", so the browser draws them the same way.
- **Styles are written in one source, `assets/css/src/strategy.css`, and split by
  `scripts/clean/split_css.py`** into `assets/css/strategy.css` (shared) and `assets/css/strategy/<component>.css`.
  A page is sent the shared file and the components its content names (`hri_clean_styles()`); then
  `node scripts/minify-css.mjs`. Edit the source, never the split files.
- What the server adds when the page is shown: the arrow after "SCROLL", the spark before a closing note, the
  arrows of a figure label, the round marks of the Technology line, the arrows of the problems list, the arrow of
  a button that jumps down the page.
- What the script adds: the header that slides away, the pin on a phone (Culture stages, People problems),
  every figure's progress with the scroll, the joining lines of `converge`, the dots of `index`.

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

21. **A sticky bar with a blurred backdrop is drawn again when its container's end pushes it**, and its text
    comes out a shade off. Use live's own arrangement: a plain sticky holder around the bar, the bar itself
    `position: relative`, both inside the group that bounds the sticking.
22. **Live's site script decides fonts at load:** an element with its own Latin text of 34 px or more gets
    Fraunces, letter-spacing -0.01em and balanced wrapping; below 34 px a heading keeps its own font, the
    kit's letter-spacing (-0.005em) and normal wrapping. A heading that crosses 34 px between widths changes.
23. **`#mk *{margin:0}` on live cancels most margins written in a figure's own CSS**; only the `!important`
    ones survive. Measure, do not read the rule.
24. **Core's defaults change text widths and positions:** button links carry `word-break: break-word` and
    `align-content: center` (a stretched link centres its text; live leaves it at the top), the theme adds
    `text-rendering: optimizeLegibility`, body `overflow-wrap: break-word`. Reset them inside a clean template.
25. **Core `.wp-block-buttons` is a centred flex row and outranks a single class.** Use `.wp-block-buttons.x`;
    make the wrappers `display: contents` where live's link itself is the flex item.
26. **A Cover writes its picture position on the element**; a different position needs `!important`.
27. **A computed `top` with a transition is a mid-way value just after load.** Read the custom property.
28. **Bold Thai needs the 700 file** (live loads IBM Plex Sans Thai 300 to 700); without it the browser
    thickens 600 and every bold line is a few pixels wider.
29. **Where live nests an inline icon in a line box, its place is exact to 1/64 px.** Give the icon the same
    box (padding to the line's height) instead of centring it; a centred icon lands a pixel off at some widths.
30. **A class name shared by two things on live carries both rules.** People's "70+" line has the class of a
    whole section and so its padding (110/120 px); the clean page keeps the look, with a comment.
31. **A section that is also a jump target has `scroll-margin`, which moves the harness's scroll.** `shot.py`
    turns scroll margins off on both sides.
32. **Component files load after the shared file.** A component rule that relied on a shared rule further down
    the source (tablet padding of all parts) wins after the split; give the component its own rule there.
33. **Harness states run in sequence on one page.** A run of only the click states has another scroll history
    than a full run; do not compare the two.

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

Proposed in round 3, approved by Jimmi on 28 Dec 2026 (decision card, "รับทั้ง 2 ข้อ"):

| # | Where | Difference | Reason |
| --- | --- | --- | --- |
| 6 | Culture Strategy, "steps" section, 768 | Clean page shows a readable one-column list (1794 px tall); live is 3612 px | Live is broken at this width: its two-column grid squeezes each step's text to zero width, words stack one per line and run into the next heading |
| 7 | People Strategy hero, all widths | Up to 36 colour levels along edges of the photo (35% of the picture, not visible side by side) | Live serves the 2400 px original; the block site caps uploads at 1600 px (site-wide speed rule in hri-core `images.php`) |

Proposed at the end of round 6, approved by Jimmi on 29 Dec 2026 (decision card, "รับข้อ 10"):

| # | Where | Difference | Reason |
| --- | --- | --- | --- |
| 10 | Next Director, Round Table, Lean, New Manager | Page styles are smaller than live's but not halved: 33 vs 60 KB, 54 vs 72, 43 vs 59, 45 vs 50 | These pages carry many drawings and behaviours of their own; PageSpeed mobile is 91 to 98 on all four, so cutting further would cost detail for little gain |

Proposed at the end of round 7, approved by Jimmi on 29 Dec 2026 (decision card, "รับข้อ 11"):

| # | Where | Difference | Reason |
| --- | --- | --- | --- |
| 11 | Negotiation Mastery, Oxygen Leadership | Page styles are not halved: 65 KB against about 60 KB on live, and 64 against about 68 | What is left is the look of these two pages alone; PageSpeed mobile is 91 and 90 |

## Round 3 result, Strategy pages (local build, 28 Dec 2026)

Local build against the frozen live captures, 139 pictures: 68 identical; 34 no larger than live's own repeat
noise; 37 above it. Of those 37: 12 are the opening photo (the title's Fraunces a hair lighter over the photo,
at most 4 levels, and exception 7); 2 are exception 6 and the tablet floating button over it; the rest are
weak differences of 1 to 9 levels in resampled section photos on tablet and phone, and a few small ones:
Business introduction on a phone (third item's title 2.3 px right: live's flex shrinks the number, 4639
pixels), People joining lines (90 pixels), People dots on a phone (17 pixels).

Per page: Culture 88 blocks, 12 groups (14%); Business 113, 18 (16%); Technology 81, 11 (14%); People 101,
18 (18%); 0 invalid, 0 Elementor classes. Styles sent per page (minified): Culture 22.0 KB, Business 24.5,
Technology 24.0, People 31.3; the converted pages sent 61.7, 64.4, 65.0 and 77.7 KB.

## Round 3 result on staging (1.8.4) and the Transformation Solutions page (1.8.5)

Strategy pages on staging against the frozen live captures, 139 pictures: 60 identical, 42 no larger than
live's own repeat noise, 37 above it (the same list as the local build; the scope menu differs by one colour
level on staging). PageSpeed mobile on staging: People 95, Business 91. Editor: 0 invalid blocks; a changed
paragraph and heading saved without any section changing height.

The page above them, /transformation-solutions/ (template `page-grand`, generator `scripts/clean/grand.py`,
spec `scripts/parity/specs/grand.json`, frozen live captures in the project files under
`parity-baseline/grand-2026-12-28/`): 65 blocks, 7 groups (11%), 0 invalid, 0 live classes. It reuses the
Strategy opening picture and closing line and adds five components to the same style source: stats, quote,
diagram, pillars, partners. Styles sent: 28.8 KB minified (the converted page's own file alone was 44.5 KB).
Local build, 24 pictures: 12 identical, 12 differ by 1 to 5 colour levels with no strong pixel: the opening
photo (as on the Strategy pages), the four scope links' corners (2 levels), the picture cards' text (the
same pixels differ between two live captures on a phone), the phone figures' lines (1 level).

Lessons from this page:
34. A drawing that changes on a timer (the four circles light in turn) has no picture "at rest". The spec
    gives it a state of its own that lights one circle and stops the turn-taking on both sides.
35. Live's faded text (`opacity` on a wrapper) only matches with `opacity` on the block, not with a
    see-through colour. A block that fades must not carry a border; draw the border from a neighbour.
36. A rule that lets pieces rise into place sets `opacity` and `transform`; a faded piece keeps its fade
    through a variable (`--fade`), and a hover that moves the piece must be stronger than the rise rule.
    On live the rise rule also cancels a fade set on the same element (the diagram's paragraph is plain white).
37. Component files load in alphabetical order after the shared file. A rule shared by several components
    is written to each file, so a later file can undo a narrower rule of an earlier one: give the narrower
    rule one more step of weight (`p.ts-kicker`).
38. Live's kicker is an inline box in a 30px line: 9.453125px above it, 0.953125px below. Rounded values
    move the text by a fraction of a pixel and every letter differs.
39. The theme sets `text-rendering: optimizeLegibility`; live's drawings use `auto` and the body weight 300.
    Small Latin labels inside a drawing come out wider without both.
40. Live's cards (`hri-card`) lift 6px with a shadow on hover, set with `!important` in a site-wide rule
    that is not in the page's own styles. Read hover rules from the running page, not from the page's files.

## Round 2 result: the frame every page shares (header and footer, 1.8.6)

Spec `frame` (`scripts/parity/specs/frame.json`) shoots the header and the footer of any page, at rest and with
the footer's phone number and a social circle hovered. Frozen live captures of three kinds of page
(Transformation Solutions, Contact, an In-House course): `/mnt/project-files/parity-baseline/frame-2026-12-28/`.
`python3 scripts/parity/frame_count.py <baseline> <candidate>` counts the differences outside the language
links, which live has and the block site leaves out until EN/JA return (Jimmi's standing decision: EN/JA on hold).

Local build against live, 24 pictures: Transformation Solutions and the course page have no strong pixel left
(4 identical, 15 differ by 1 to 9 colour levels on at most 153 pixels: the arrows and the menu sign are drawn
through a mask, circle edges). The 5 footer pictures of the Contact page still differ: that page is an old
converted page whose content ends half a pixel off, which moves every letter of the footer; it is rebuilt in
round 5. Culture Strategy (19 of 38 identical, was 18) and B2B (41 of 54, the rest on the exception list) were
run again after the shared changes.

What was wrong in the frame, all fixed in `base.css`, the logo files and `hri-core/blocks/logo`:

41. The theme's logo was another drawing of the same mark. Live's header writes the logo into the page as an
    `svg` and moves the mark and the lettering by other amounts on small screens (36 and 12 units on wide
    screens, 24 and 0 below 1025px). The block now writes the same drawing inline; the rule is in `base.css`.
42. **Match live's boxes to 1/64 px, never nudge until one page matches.** The picture of a half-pixel edge
    depends on where the footer starts on that page; an offset tuned on one page was wrong on the next.
43. Live's tablet footer is in percent (4% at the sides, columns 35/25/40%, social row 85% minus 20px); whole
    pixel values were up to 0.4px off. On wide screens the three filled circles sit 0.5px under the envelope's.
44. Live's footer phone number carries `text-shadow: 0 0 0 rgba(0,0,0,.3)`, which changes the letter edges by
    up to 3 levels. Look for such leftovers with the computed styles of every ancestor, not by eye.
45. The theme's `text-rendering: optimizeLegibility` on `body` is gone (live uses `auto`).
46. Live's header differs by page: the In-House course pages have no language links, so the menu sits against
    the contact button, and its ink is the darker `#0b1d26` (the menu sign keeps `#0b2427`).
47. "Fraunces Live" (the file with the optical-size axis) is declared once in `base.css` for 500 and 600;
    `strategy.css` adds upright 400 and the italics its pages need.

## Round 4, Japanese Concept (1.8.7)

`/japanese-concept/` is built by `scripts/clean/grand.py japanese-concept` on the template `page-grand`: it
shares the opening picture, the figures row and the closing line with Transformation Solutions and adds three
components of its own, `thesis` (one statement over two columns), `ways` (three rows under a kanji sign) and
`programs` (picture cards, the first twice as tall). `grand.py` now builds whatever sections the live page has,
in live's order. 57 blocks, 8 groups (14%), 0 invalid, 0 live classes; the editor saves a text edit with no
section changing height. Frozen live captures: `/mnt/project-files/parity-baseline/grand-japanese-concept-2026-12-28/`.

Local build against live, 20 pictures: 4 identical; 11 differ by 1 to 16 colour levels on small areas (faded
text 1 level, button and circle edges); the 5 pictures of the hero and the programme cards differ in the photos
only (up to 72 levels along fine detail), because live serves 2000 px originals and the block site caps uploads
at 1600 px. That is exception 7 again (waiting for Jimmi), now for every photo wider than 1600 px.

48. **A `unicode-range` on a web font moves the text.** The browser takes a line's height from the first font
    that holds a space; with a range that leaves the space out it is the next font in the list, and the signs
    sat 8px higher than on live. A font cut down to a few signs is declared without a range.
49. `1fr` columns grow with their content (a long number widened its column on a tablet); live's equal columns
    need `minmax(0, 1fr)`.
50. A class name is checked against the whole source before use: `ts-lead` already belonged to the Culture
    steps, and the new section silently took its width.
51. Live's "more" line in a card is an inline box inside a 21px line: 15.703125px above, 0.203125px below.

## Round 4, DO WA KEI (1.8.8)

`/japanese-concept/do-wa-kei/` is built by `scripts/clean/dowakei.py` on the template `page-grand`, with nine
components of its own: `gate` (opening picture), `facts`, `ask` (four cards that turn), `check` (one question),
`bowl` (the kintsugi bowl and four dimensions), `motto`, `journey` (three parts, each a picture with three
drawings), `apply` and `dock` (floating button, bar on a phone). 171 blocks, 22 groups (13%), 0 invalid, 0 live
classes; the editor saves a text edit with no section changing height. Spec `scripts/parity/specs/dowakei.json`,
frozen live captures `/mnt/project-files/parity-baseline/dowakei-2026-12-28/`.

Local build against live, 43 pictures at three widths: 18 identical; 25 differ, none visibly. What is left:
photos (live serves originals wider than 1600 px, exception 7), the number on the back of a card and its arrow
half a pixel apart, the figures' text (live fades the box, the block fades the colour: edge pixels), one sign of
the seal, the floating button's icon edge (35 pixels), and on a tablet the last pixel column of the opening
picture in the harness capture only (a plain screenshot of the page does not show it).

Not met on this page: "page styles at least halved". Old 58.5 KB (v2 10.2 + page 48.2, minified), new 50.2 KB
(shared 18.3 + nine components 31.9). The old sheet was already written for this page alone and the page is
mostly behaviour (turning cards, bowl, drawings), so there was little to drop. Reported to Jimmi with round 4.

52. **A stylesheet rule copied into several component files must be a plain selector list.** `:is(.a, .b)`
    kept in each file let the copy in a later file win over another component's own rule.
53. **The live page loads no italic Fraunces here**: its italics are the upright face slanted by the browser. A
    family with the upright file only ("Fraunces Upright") gives the same glyphs; the real italic is lighter.
54. An inline `svg` in a `div` leaves room under it for the line's descenders (10px at 20px/30px). A block-level
    `svg` does not, so that room is added to its margin, and a centred drawing sits 5px higher.
55. A state that follows the scroll (the bowl's seams) is not repeatable after other states have scrolled the
    page. It gets a state of its own: scroll the section to the centre, cancel its animations, wait.
56. States that depend on the ones before them are captured in the same order on both sides. A capture of a
    few states alone (`SHOT_ONLY`) is compared only with a capture made the same way.
57. **CSS counters skip hidden elements.** On a phone one card shows at a time and every card said "01"; each
    card sets its own number.
58. A shade laid over a section must sit where live has it in the paint order. Live's dark pool was a layer
    between the large sign and the drawing; as the background of the box holding both, the sign came out 20
    levels brighter. It is a pseudo-element with `z-index: 0` after the sign.
59. Live measures a block it holds in view on a phone before any card of it is open, so the tall box around it
    depends on the block's height with the cards hidden. Gaps that live keeps outside the cards (56px + 8px
    under the bowl) must not be row gaps of the cards.
60. A margin on the first child of a flex item stays inside the item. When a part is wrapped in the tall box of
    a held block inside a flex column, the space over the part moves to the box.
61. The theme's rule for every button (`.wp-element-button:hover`: lift 2px, brighter) reaches buttons that are
    not buttons of the site's look, such as a two-way switch. Such a control turns it off.
62. **Live's "card" hover is decided per element as the page loads**: a site-wide script marks bordered,
    rounded buttons as cards only when they are tall (the dimensions with two rows of text on a tablet: 137px
    yes, 106px no), and never on a phone. The same test runs here (`is-card`, 120px). Check a hover on every
    width before writing it down as a rule of the page.

## Round 4, In-House catalog pages: Business Development, Leadership Development (1.8.9)

Both pages use live's "mk" system and are built by `python3 scripts/clean/catalog.py business-development
leadership-development` (run in `scripts/clean`; template `page-grand`). Spec `specs/catalog.json`. Components:
`gate` (variant `ts-gate--catalog`: figures and links down the page), `preface`, `catalog` (areas, tabs,
courses), `apply` (variant `ts-apply--close`). A course is a core image with its title as the caption; an area
and the courses under it are `hri/step` blocks, so the client adds a course by adding a picture to an area.
The page script counts the courses of each area, writes the count and the tag on each picture, builds the tabs
and puts away an area without a course (and the link to it).

Frozen live baseline: `/mnt/project-files/parity-baseline/catalog-2026-12-28/` (60 pictures).

Local build against it, 60 pictures: 10 identical, 23 no larger than live's own repeat noise, 27 above it. Of
the 27, 11 are the section head of Leadership Development on a tablet and a phone (proposed exception 8,
below); the rest have no strong pixel: the opening photo (exception 7), the closing band's gradient (1 to 3
levels over the whole band, up to 23 at button corners), the down arrow in a link (171 pixels, up to 18 levels)
and text edges of 1 to 3 levels.

Editor: Business Development 48 blocks, 5 groups (10%); Leadership Development 65 blocks, 8 groups (12%); no
invalid block; a text edit saved from the editor leaves every section's height as it was.

Styles: old 58.1 KB and 60.8 KB (shared v2 10.2 + the page's own sheet), new 34.9 KB (shared 18.3 + four
components 16.6). That is 40% less, not half. Reported to Jimmi with round 4.

Exception 8 (accepted by Jimmi, 28 Dec 2026): **Leadership Development, head of each course group, 768 and 390.**
Live is broken at these widths: the large number takes the whole row, so the group's name ("Lead Self") starts
at the right edge of the screen and is cut off. The clean page shows the number with the name beside it. The
head keeps live's height, so everything under it is in the same place.

Exception 9 (accepted by Jimmi, 28 Dec 2026): **Article thumbnails are sharper than live.** Live stretches a
small thumbnail file over the card; the block site serves a file of the right size. Same picture, same box,
finer detail, so every card with an article thumbnail (Blog, Home) differs from the frozen picture.

63. **A dynamic block needs `supports.anchor` to keep an anchor.** Without it the generator's check dropped
    the attribute silently and links to the areas found nothing.
64. `hidden` on a block's wrapper loses against the block's own `display`; a control the script puts away
    needs a `[hidden]` rule in the component.
65. Live's line icons are drawn with a 1.5px stroke that does not scale with the drawing; as a mask at 16px
    the stroke is 2.237 in a 24 box.
66. Adjacent margins collapse on live (a head's 36px under it and the tabs' 28px over them give 36px) but not
    between grid rows; the grid gets the difference only.
67. When live is broken at a width, keep the broken part's height (here a second line of kicker and a text
    column one gap short), so the rest of the section still compares pixel by pixel.

## Round 4, the In-House page and the light template family (1.8.10)

`/in-house/` uses live's light "hri-a" system, which Home, About, Contact and the Public Training page also
use. It is the first page of a second template family: template `page-light` (`main.lt`), styles in
`assets/css/src/light.css` (split by `scripts/clean/split_css.py` into `light.css` + `light/<component>.css`,
the same way as the Strategy family), behaviour in `assets/js/light.js`, generator
`python3 scripts/clean/light.py in-house` (run in `scripts/clean`), spec `specs/light.json`.

Components: `hero` (Cover), `statement`, `courses`, `nudge`, `reasons`, `clients`, `faq`, `consult` (with the two
buttons that stay on screen), `tagline`. Shared: `lt-kicker`, `lt-lead`, `lt-serif`, buttons.

How the content is kept simple for the client:

- A course is a core image with a caption: the kind in `<em>`, then the linked title. The list of kinds over
  the grid is a core list (set name, kinds under it). The page script turns that list into the filter panel
  (search box, options with counts, the line "แสดง n หลักสูตร", chips, clear) and hides the list. A new course
  is a new picture; a new kind is a new list item. The search reads the caption and the picture's alt text
  (live also searched hidden keyword text that the block page does not carry).
- The clients are a core gallery; the script shows sixteen and the button brings the rest.
- The questions are core details blocks; the script keeps one open.
- A reason is an `hri/step` with a heading and a paragraph; the star is drawn by the stylesheet.

Result (local build against the frozen live pictures, 53 pictures at 1440 / 768 / 390): 6 identical, 47
differ, 29 of them within live's own repeat noise; 7 are the consult section, which is shorter by live's
reCAPTCHA row (exception 1: 60 px on desktop and tablet, 59 px on a phone, where the fields also stack as on
live). What is left above the noise: the hero photo (exception 7, no strong pixel), the closing line and the
floating buttons, both of which sit on a different fraction of a pixel because the page above them is 60.19 px
shorter, and the chat icon of the LINE button (a mask instead of an inline drawing, 116 pixels).
137 blocks, 10 groups (7%), 0 invalid, 0 Elementor classes; a text edit in the editor keeps every section's
height. Styles: 22.6 KB minified for the whole page against 82.2 KB for the old page stylesheet; the old
`pages/in-house.css` and `pages/in-house.js` are removed. Baseline:
`/mnt/project-files/parity-baseline/light-in-house-2026-12-28/`.

Team Simulation (`/in-house/team-simulation/`) is on live a page with only its title. It is now one heading in
a `lt-plain` section on the same template (live's plain page: a 1140 / 800 / 600 / 500 px column, title
40px/48px weight 500, 8px over and 16px under). Title box equal to live at the three widths; the old
`pages/in-house__team-simulation.css` is removed. `lt-plain` is the component for any page that is only words.

Lessons:

68. Layout rounds every length down to 1/64 px. A box built from "2.81px + a 26.39px line" came out 1/64 px
    shorter than live's "line-height 1.65 inside a taller box", and that 1/64 moved every 1px line below it by
    a pixel. Compare section tops to three decimals before looking at pictures.
69. A core gallery sizes its pictures with `figure.wp-block-image:not(#individual-image)`, which weighs as much
    as an id. A grid of logos needs the same selector to set its own widths and to hide items.
70. Live sets English headings in Fraunces by script, only where the computed size is 34px or more and the text
    has no Thai. With fluid sizes that is a width rule: the section heading turns serif from 945px, the closing
    line from 1134px. On tablet and phone both are IBM Plex Sans Thai on live.
71. The Cover's dim layer is hidden by `.has-background-dim-0`; a gradient drawn on that layer needs the class in
    its selector. A photo that should fill the section is a plain Cover image, not a repeated background.
72. A grid's row gap also falls between the heading rows of the section. Where the cards wrap to more rows, give
    the later cards a top margin instead of a row gap.
73. A site-wide rule can live outside the page's own stylesheets (live's button lift, glow and brightness on
    hover comes from the global custom code). Read hover values from the live element, not from the rules list.
74. Chrome's smooth scrolling makes a quick scroll-through skip parts that appear on view; the harness turns it
    off, a hand-written probe must do the same before judging what is revealed.

## Round 5, Home (1.8.11)

Home is a page of the light family (template `page-light`, `assets/css/src/light.css`, `assets/js/light.js`).
Generator `python3 scripts/clean/home.py`; spec `scripts/parity/specs/home.json` (path `/`); frozen live baseline
`/mnt/project-files/parity-baseline/light-home-2026-12-28/` (49 pictures at 1440, 768 and 390).

Blocks (147, 10 groups = 7%, 0 invalid, every section `contentOnly`):

| Part | Blocks | Component |
|---|---|---|
| Slides | a Group of seven Covers (`lt-slide`: heading, sentence, button); a hidden h1 before them | `slider` |
| Words under the slides | drawing (`hri/svg`) + paragraph | `intro` |
| Three courses | three Images with a link and a caption | `highlights` |
| Services | three `hri/step` (number, heading, text, link) + the drawing (`hri/svg`) | `services` |
| Figures | four paragraphs, the number in `<strong>` | `stats` |
| Clients | as on the In-House page | `clients` |
| Leaders | two Media & Text, each with a Quote (the name and role are its citation) | `messages` |
| Pictures | a Gallery (`lt-rail`) | `gallery` |
| Articles | a Query of the three newest posts: featured image, category, title, read more | `posts` |
| Closing line | as on the In-House page | `tagline` |

What the script builds from them: the row of names under the slides, the stop button and the two arrows; the
count-up of the figures; the two round buttons of the row of pictures (shown only where the row is wider than the
screen). Without the script the first slide shows and everything else is plain content.

Result, local build against the frozen live pictures (49): 21 identical, 14 within live's own noise. The rest:

- Slides: 0 strong pixels; the photo differs by up to 18 levels (a Cover's `<img>` is scaled by another path
  than live's CSS background; same finding as the In-House opening, exception 7).
- Leaders: the top pixel row of the second photo (live draws it on a half pixel), and the edges of the name.
- Article cards: the pictures (live stretches the 300px file; here the browser picks a file that fits) and the
  moment of the hover zoom.
- Highlights: 6 pixels at the card corners.

Styles of the page: 26.9 KB minified (shared file + ten components) against 91.2 KB before.

Lessons:

75. A `<button>` centres what is in it. A row of buttons whose labels have one or two lines needs
    `display: flex; flex-direction: column; justify-content: flex-start`, or the short ones sit lower.
76. `font: 400 13px/1.3 inherit` is not a valid shorthand and is dropped whole; set the parts.
77. Live can load a font for a handful of signs (Kanit for the 01, 02, 03 inside the drawing of the services). Check
    `document.fonts` for families the design tokens do not name; the theme carries a cut with the digits only.
78. A line that live draws with `position: absolute` takes no room. A measured box that starts at the same place as
    its first child says so.
79. Probing a part that rises into view right after a quick scroll measures it 18px low on both sites. Wait for
    the rise (or read the boxes relative to the row) before believing an offset.
80. Elementor's post cards fit a picture by its shape with a class set by script (wider than the frame: by
    height). The same is done here (`is-wide`), or 16:9 pictures are a third of a percent larger.
81. A kind of article that is only the site's default category is not printed (`lt-badge` filter in
    functions.php): live removes it the same way.
82. A rule placed after a media query wins over it at equal weight. Where a component's narrow-screen rule comes
    before the rule it changes, give it more weight or move it.

83. Live's wrappers can double a margin: the sentence under an About heading has its margin on the wrapper and on
    the paragraph (36px over it, 24px under), and nothing collapses them. Read the gap between the boxes, not the
    declared margin.
84. In a flow of paragraphs two margins that meet collapse into the larger one. Where live keeps both (a grid
    item, a wrapper), write the sum.
85. A heading can inherit a letter spacing in pixels from a wrapper with another font size. The smaller About
    headings carry the spacing of a usual heading (`clamp(30px, 3.6vw, 44px) * -0.005`).
86. Chrome places an inline drawing on whole pixels by its outer box. A drawing given padding to sit inside a tile
    lands on another fraction than live's bare drawing; draw the tile behind it (`::before` of the section) and
    leave the drawing its own box.
87. A picture live loads from another site (the second leader's photo on About) is brought into the media library
    by the importer like any other. The test machine cannot reach that site, so both captures show an empty
    frame there and the local copy of the block is marked invalid; staging has the picture.

Home on staging (1.8.11): the same numbers as on the test machine (49 pictures: 21 identical, 14 within live's
noise, no strong pixel in the posts button hover). PageSpeed mobile 99 (LCP 0.5 s). Its accessibility check named
two things, fixed with 1.8.12: the dots of the slides had no name once their words are hidden on a small screen
(`aria-label`), and the three course pictures were links without a name (live keeps the words inside the link;
here the picture's alt carries them).

## Round 5, About (1.8.12)

`/about/` on the light template. Generator `python3 scripts/clean/about.py` (class About(Home)), spec
`scripts/parity/specs/about.json`, frozen live baseline `parity-baseline/light-about-2026-12-28/`.

| Part | Blocks |
| --- | --- |
| Mission, Vision, Core Value (`lt-about`, `is-first`, `is-flipped`, `is-soft`) | Group: Image (or `hri/svg` drawing), small line, heading, sentence, text |
| Leaders (`lt-messages is-soft`) | Media & Text `lt-message is-long`: opening words, text, name, position as paragraphs |
| Clients, newest articles, closing line | as on Home and In-House |
| Social Impact (`lt-social`) | Group: small line, heading, two paragraphs |

Local against frozen live, 29 pictures: 7 identical, 15 within live's noise. The rest: the second leader's
photo (lesson 87), article thumbnails (as on Home), ends of the three drawn lines (135 px at most).
100 blocks, 8 groups (8%), sections `contentOnly`, a text edit keeps every height. Styles 17.1 KB (shared plus
six components) against 59.7 KB.

About on staging (1.8.12): the second leader's photo stayed a link to the group's site, because the importer
takes pictures from named hosts only; `www.hri-japan.co.jp` is named from 1.8.13 on, so the photo is copied into
the media library on the next import.

88. A page can set `scroll-padding` on `html` (live does, for its fixed header). Bringing a section into view then
    stops that far from the top, and a section a little lower than the screen is drawn only in part: the rest of
    its picture is white. `shot.py` now sets the padding to 0 on both sides.
89. A part whose content comes from another site and is never the same twice (a map) keeps its room but is not
    drawn: `"blank"` in the spec.
90. Where an accepted exception removes a row (the reCAPTCHA note), everything under it starts on another
    fraction of a pixel and no picture below is identical. To check the rest, give the row's room back for one
    capture (a margin of the row's height, never committed) and compare: Contact's companies and closing line are
    identical that way.
91. Live's contact form is plainer than the form of the other light pages (labels 18px in #333, a dark button
    that is not full width). The pin is live, so the component has its own form rules.

## Round 5, Contact (1.8.13)

`/contact-us/` on the light template. Generator `python3 scripts/clean/contact.py` (class Contact(Light)), spec
`scripts/parity/specs/contact.json`, frozen live baseline `parity-baseline/light-contact-2026-12-28/`.

| Part | Blocks |
| --- | --- |
| Opening (`lt-hero is-dark`, with `lt-hero__label`) | Cover: label, h1, sentence |
| Ways to reach us (`lt-contact is-soft`) | two `hri/step` cards (`lt-contact__way`, `is-phone`), `hri/embed` map, Group `lt-contact__form`: heading, `hri/lead-form`, note |
| Companies of the group (`lt-companies`) | heading, two `hri/step` cards (`lt-company`) |
| Closing line | as on the other light pages |

28 blocks, 4 groups (14%), no invalid block, sections `contentOnly`, a text edit keeps every height. Styles
11.0 KB against 42.9 KB.

Local against frozen live, 17 pictures: none identical as captured, because the form has no reCAPTCHA note
(exception 1: 59px on a desktop, 41px on a tablet, 59px on a phone). With the row's room given back (lesson 90)
at 1440: companies and closing line identical; the form section differs only in the note itself; the opening
differs weakly (photo, exception 7). The footer's half-pixel offset noted in round 2 is gone with the old page.

92. A core Query Loop on a page numbers its pages `?query-1-page=2`; the site's addresses are `/blog/2/`. Core
    also calls `/blog/2/` "not found" (the page's own text has no second page) and sends it back to `/blog/`.
    `hri-core/inc/query-paging.php` lets the number through, hands it to the query and writes the links the
    old way. It acts on any page that holds `core/query-pagination`.
93. A `button` and an `input` do not take the page's font by themselves. Without `font-family: inherit` the
    search button measured 2.5 px wider and 0.25 px lower than live's.
94. Text under 400 weight: the light pages' body is 300; live's page numbers are 400. Compare the weight of
    every small text, a lighter cut passes for "the same" at a glance.
95. The local test site has no Thai language files, so dates read "12 October 2026" there and
    "12 ตุลาคม 2026" on staging. Judge the dates on staging only.
96. Live's search button turns the old theme's pink (#c36) under the pointer: an accident of the old theme's
    reset, kept as live has it and listed for Jimmi.

## Round 5, Blog (1.8.14)

`/blog/` on `page-light`: generator `scripts/clean/blog.py` (class `Blog(Home)`), spec `specs/blog.json`,
frozen baseline `/mnt/project-files/parity-baseline/light-blog-2026-12-28/`.

- Opening `lt-hero is-dark is-tall`; section `lt-posts lt-blog`: kicker, heading, `hri/blog-bar` (kinds of
  article in live's order through its new `first` attribute, search), then a core Query Loop of twelve cards
  (picture, kind, date, title, read more) with `core/query-pagination`.
- `hri/blog-bar` no longer prints the old `bq-` and `hri-btn` names (`hri-blog-bar__kinds`, `__kind`,
  `__search`). `hri/posts` is no longer used by any page.
- 21 blocks, 2 groups (10%), 0 invalid; editing text keeps every height. Styles 14.8 KB against 43.1 KB.
- Local against frozen live, 16 pictures: 5 identical; every part has live's size at the three widths. What
  differs: dates (lesson 95), card pictures (the block site's are sharper), the opening photo (weak, exception
  7), 8 strong pixels in the search field's ring.

Blog on staging against frozen live (16 pictures): 6 identical, 3 within live's noise. The rest: card pictures
(sharper than live's), the opening photo (weak), 8 strong pixels in the search ring, 34 in the "next" arrow.
Dates read in Thai there. `/blog/2/` answers with the second twelve.

97. Live can ask for a font cut it never loads. The Privacy Notice asks for italic Fraunces at 300 while only
    the upright 400 to 600 is loaded, so the browser leans the upright 400 itself. A real italic is 10% narrower
    and lighter. The clean page declares the upright file under a name of its own ("Fraunces Leaned") and lets
    the browser lean it: same width to 1/100 px.
98. A number drawn by a counter in `::before` with a colour run through its letters: when the box is made taller
    to hold room under the number, the run stretches with it. Give the run the number's own height
    (`background-size`).
99. A margin on a `::before` block collapses with the next block's margin; live's number sits in a box of its
    own, so both stay. A fixed height on the `::before` keeps the heading's margin.
100. The light pages balance headings and tighten their letters; a page with a look of its own (the notice)
     needs `text-wrap: wrap` and `letter-spacing: normal` on its headings, and 300 on its paragraphs.

## Round 5, Privacy Notice (1.8.15)

`/privacy-notice/` on `page-light`, component `legal`: generator `scripts/clean/privacy.py`, spec
`specs/privacy.json`, frozen baseline `/mnt/project-files/parity-baseline/light-privacy-2026-12-28/`.

- `lt-legal-head` (kind, title, count); `lt-legal`: `lt-legal__contents` (only its title is content: the list
  of parts is drawn by `light.js` from the headings, as live's script does), `lt-legal__lead`, nine
  `lt-legal__part` (heading, paragraphs, one core table); the last part's text sits on `lt-legal__card`.
  The numbers 01 to 09 are counted by the styles. The reading bar is `lt-legal__bar`.
- 82 blocks, 14 groups (17%), 0 invalid; editing text keeps every height. Styles 9.6 KB against 29.3 KB.
- Local against frozen live, 39 pictures at three widths: 38 identical, 1 differs by one colour level.

## Round 6, Public Training (1.8.16)

`/public-training/` on `page-light`, component `pub`: generator `scripts/clean/public.py`, spec
`specs/public.json`, frozen baseline `/mnt/project-files/parity-baseline/light-public-2026-12-28/`.

- Parts: `lt-pubhero` (cover; the card `lt-pubhero__next` and the figures `lt-pubhero__stats` are plain text the
  script fills), `lt-pubwhy` (three `hri/step` cards with an `hri/svg` sign), `lt-pubcourses` (head, then one
  `hri/step` row a course: picture, kind, name, sentence, link; the course colour is the step's new `tone`),
  `lt-pubyear` (the schedule block and the key), `lt-pubband`.
- Script `assets/js/light/pub.js`: a component may now bring a script of its own
  (`assets/js/<template>/<component>.js`), loaded only on pages that name the component. It reads every class
  from the schedule block and writes the next class into the opening and the rows, sorts the rows, builds the
  filter and draws the year chart (`lt-gantt`) in place of the block's table. Past or coming is decided in the
  browser, so a cached page is right every day.
- Class data: a run can now carry `more` (label + days: final presentation, study trip, follow-up), `name`,
  `label` (words in place of the dates), `month` (YYYY-MM, days not fixed yet) and `span` (only first and last
  day known), editable in the "รอบเรียนและราคา" block and in the schedule block. `days` are the class days only.
- 114 blocks, 6 groups (5%), 0 invalid; editing text keeps every height. Styles 20.3 KB against 51.0 KB;
  old `pages/public-training.css` and `.js` removed.
- Local against frozen live, 24 pictures at three widths: 6 identical, 18 within live's own repeat noise
  (at most 50 strong pixels: the "o" of the mail address in the closing band; the square of the chart key).

Lessons:

101. Live holds its page scripts back until the visitor first moves (the cache plugin's "delay JS"). A page a
     script draws is empty in a plain capture: the spec key `wake` moves the pointer once and waits.
102. A page that shows days to go and a today line can only be compared on the day its baseline was frozen,
     with the same class dates on both sides.
103. Live adds its font helper classes (`hri-fr`, `hri-w4`) to some script-drawn parts only on some loads. The
     frozen pictures decide: the figures in the opening are the text face at 600, the date on the card is 300.
104. Live's serif file does have figures: where figures look sans on live the helper class was simply absent.
     The year in the schedule heading is serif only from 1215px (heading 34px or larger).
105. `backdrop-filter` stops blurring when an ancestor carries an animation: animate the blurred element itself.
106. A circle drawn with `radial-gradient` is dithered and differs from a `border-radius` circle by one level
     all over: draw it as an inline SVG background.
107. A sign that comes from a fallback font on live (the square before the chart key, from Noto Sans JP) is
     drawn by the styles, sized from the frozen picture, so it does not depend on the visitor's fonts.
108. A flex item with `font-size: 0` text still takes part in `gap`: an icon-only button needs `gap: 0`.
109. Rows without a wrapper: a grid with `1fr auto auto auto 1fr` rows centres three text blocks beside a
     picture that spans all five rows.
110. Live overrides its own breakpoints in later rules (row arrow hidden from 760px, not 900px; band buttons
     left-aligned only from 760px): read the widths off the pictures, not off the first rule found.

## Round 6, AHEAD: Cambridge (1.8.16)

`/public-training/ahead/` on `page-light`, component `ah`: generator `scripts/clean/ahead.py`, spec
`specs/ahead.json`, frozen baseline `/mnt/project-files/parity-baseline/light-ahead-2026-12-28/` (46 pictures).

- Parts: `lt-ah-menu` (the page's own sticky menu; the site header is not sticky on this page), `lt-ah-hero`
  (cover, facts as a list), `lt-ah-stats` (list), `lt-ah-pain` (ordered list, numbers by counter),
  `lt-ah-keys`, `lt-ah-strip` (core gallery), `lt-ah-agenda` (core details, numerals by counter),
  `lt-ah-speakers` and `lt-ah-price` (`hri/step` cards), `lt-ah-band` (cover).
- Script `assets/js/light/ah.js`: on a phone each agenda item opens the first time it scrolls into view, as on
  live. Nothing else on the page needs a script.
- 138 blocks, 6 groups (4%), 0 invalid; editing text keeps every height. Component styles 18.5 KB against the
  old page sheet of 64.7 KB; old `pages/public-training__ahead.css` and `.js` removed.
- Local against frozen live, 46 pictures at three widths: every size equal, 5 identical, 27 within live's own
  repeat noise. The rest differ only in photographs (hero, closing band, the strip) and in the gradient of the
  large italic headings by a few levels.
- As on the earlier block page, "apply" buttons go to the application form's address; live opens the same form
  in a layer over the page.

Lessons:

111. A sticky page menu is drawn over every section the harness scrolls to. Spec key `unstick` names the
     elements to hold in the flow while pictures are taken.
112. Live loads italic Fraunces without the optical-size axis: the italic is the cut for 14px at every size.
     The upright file has the axis. Text widths gave it away; pin `"opsz" 14` where live uses the italic.
113. A cover's `min-height` copied from a rule that never applied on live made the hero too tall: read the
     computed value.
114. Base rules of a core block (details: border, padding, the "+" sign) must be reset inside a component
     that draws its own.
115. A core gallery caps a figure at the screen's width: a strip that scrolls sideways needs `max-width: none`.
116. An overlay rule that only exists under a breakpoint on live (the hero's top-to-bottom shade under 1025px)
     is easy to miss when the wide screen is matched first: capture the narrow widths before calling a part done.
117. A media rule placed before the plain rule it corrects loses. Keep a component's media rules after its
     plain rules.

## Round 6, The Next Director (1.8.17)

`/public-training/the-next-director/` on `page-light`, component `nd`: generator `scripts/clean/nd.py`, spec
`specs/nd.json`, frozen baseline `/mnt/project-files/parity-baseline/light-nd-2026-12-28/` (56 pictures).

- Parts: `lt-nd-hero` (cover, facts as a list), `lt-nd-menu` (the page's own sticky menu), `lt-nd-shift`
  (Manager and Director: a list of the two modes becomes buttons, the drawing is one `hri/svg`), `lt-nd-pain`
  (four core Details beside a gallery of four pictures), `lt-nd-out` (ring `hri/svg` + four `hri/step` cards),
  `lt-nd-quote`, `lt-nd-journey` (stairs `hri/svg`, six `hri/step` days; the bar of days is drawn by the
  script), `lt-nd-speaker`, `lt-nd-price` (card of plain text + the class dates block), `lt-nd-faq` (Details),
  `lt-nd-band`, `lt-nd-fab` (floating button). 204 blocks, 12 groups (6%), 0 invalid.
- Script `assets/js/light/nd.js`: mode buttons, the chosen challenge and outcome, the bar of days with its
  scroll spy, parts that rise into view, the floating button. On a phone it keeps live's scroll pinning (the
  mode drawing through two steps, the challenge list through four, the outcomes under a ring that stays).
- New font: Bricolage Grotesque (the price figures), `assets/fonts/bricolage-grotesque/`, OFL.
- Local against frozen live, 56 pictures: sizes all equal, 19 identical, 30 within live's own repeat noise;
  the rest are photographs (the hero's endless slow zoom, the first day's picture). Arrow icons keep about 40
  edge pixels (a mask against live's inline drawing).

Lessons:

118. A page can do without the italic file of a face: this one slants the upright cut. Ask the page which
     faces it loaded (`document.fonts`) before choosing a family; that also found a face no rule names
     (the price's Bricolage Grotesque sits in an inline style).
119. Text set smaller than its line's own font sits lower than the same text in a line of its own size: live's
     15px labels in lines made for 20px text are 1px lower. Measure the text's own box (a Range), not the
     element's.
120. A wrapper that is as wide as its content on live (the hero's column shrinks to its facts row) must shrink
     the same way: a fixed width moves everything by the difference.
121. Two grids of live flattened into one: name every track by the sum it stands for, and place a part whose
     edge is a sum of tracks by a margin instead (the sum is a hair off and the text shifts a fraction).
122. A core Details keeps its content in `::details-content`. Give it room with padding on the Details and
     place the number absolutely; a grid on the Details stretches its rows when the neighbour is taller.
123. A part that spans rows next to shorter parts stretches them. End the grid with a `1fr` row and let the tall
     part span into it.
124. `counter()` skips a hidden element: cards shown one at a time name their own number.
125. Live adds things by script that no style sheet shows: a dark soft shadow on every label inside a drawing,
     the plus and minus of the questions drawn as lines. Read computed styles of the finished page.
126. Hover states of buttons come from the site-wide rule (lift, teal glow), not from the page's own sheet:
     read them from a really hovered element.
127. Live's hover choices also follow a page that scrolls under a resting pointer; the tablet baseline holds
     such a choice. Keep the same events (`mouseenter`) so both sides behave alike.
128. A sticky part that must cover what passes under it needs the same box as live's (the ring's 10px of line
     room belongs to the box on a phone).
129. A one-column reset under a breakpoint has to beat every placement of the wide layout: one rule with
     `!important` on `grid-column` and `grid-row` is clearer than one reset per placement.

## Round 6, The Round Table (1.8.18)

`/public-training/the-round-table/` on `page-light`, component `rt`: generator `scripts/clean/rt.py`, spec
`specs/rt.json`, frozen baseline `/mnt/project-files/parity-baseline/light-rt-2026-12-28/` (72 pictures).

- Parts: `lt-rt-menu`, `lt-rt-hero` (text, the board drawing `hri/svg` with a card of plain text and lists, a
  strip of facts), `lt-rt-pain` (cover + five `hri/step` cards), `lt-rt-mission`, `lt-rt-how`, `lt-rt-turn`
  (core Quote), `lt-rt-measure`, `lt-rt-framework` (four `hri/step` cards round a wheel `hri/svg`, a core
  Details with the twelve behaviours as four lists), `lt-rt-results` (a core Table), `lt-rt-who`,
  `lt-rt-coach`, `lt-rt-gallery` (core Gallery), `lt-rt-price` (plain text + the class dates block),
  `lt-rt-faq` (Details), `lt-rt-band`, `lt-rt-fabs`, `lt-rt-form` (the enquiry form `hri/lead-form`).
  328 blocks, 40 groups (12%), 0 invalid.
- Script `assets/js/light/rt.js`: parts rise into view, the gallery becomes a row that moves by itself and by
  two buttons, every link to `#rt-ask` opens the form as a dialog (focus kept inside, Escape closes).
  Without the script the page shows everything, the gallery scrolls sideways and the form is simply hidden.
- New fonts: Outfit (Latin headings of this page) and the optical-size cut of Bricolage Grotesque 800 (the
  price figure), both OFL, in `assets/fonts/`.
- New text format "ไม่ตัดบรรทัด" (`span.hri-keep`, hri-core `editor.js`): the words live kept on one line
  with inline styles stay together, and the client can mark other words the same way.
- Local against frozen live, 72 pictures: every size equal except the form (exception 1, the reCAPTCHA note
  row: 52 px, 50 px on a phone); 5 identical, 16 within live's own repeat noise. What stays above it:
  photographs (the cover of the second part, the gallery), gradients one colour level apart over whole
  panels, and text or icon edges of a few hundred pixels (hero avatars, the faq signs, the price button).
- Styles: 6.3 KB shared + 47.3 KB for the component, against 71.8 KB before. Not halved: a third of the
  component is the page's icons and bar drawings as data addresses.
- The heading of the page is now "The Round Table" alone; the claim and the lead under it are paragraphs.

Lessons:

130. A page whose live root is `content-box` (inline styles written without a reset) gets that box model for
     its whole component (`.lt:has(.lt-rt-menu) *`). Converting every size to `border-box` by hand moved
     things by a border here and a padding there; one rule did not.
131. A shared section rule that sets `padding` or `margin` as a shorthand beats the section's own longhand
     written earlier. The shared rule reads custom properties (`--rt-top`, `--rt-end`, `--rt-gap`,
     `--rt-edge`) and each section only sets those.
132. Generic text rules of a component go in `:where()`, so that any part can restyle its text with one class.
     The few that must beat the family's resets (`h2` margins and width) are written once, at full weight.
133. Core adds the class `wp-block-paragraph` to every paragraph (WordPress 7): `p:not([class])` never
     matches. Name the paragraphs that do have a class and exclude those.
134. In a grid with a tall item spanning every row, the other items need their row written out. Left to
     auto placement, the second one takes the first free row and stretches with it.
135. A flex line breaks on the item's size after `max-width`, not on its `flex-basis`: a centred heading
     with `flex: 0 0 100%; max-width: 820px` lets the next item up beside it. Give it the full width and
     centre the words with padding.
136. Read what live shows under the pointer, not what its rules ask for. Here the cards ask for a lift, a
     border colour and a shadow; the "risen" rule cancels the lift and the inline border wins, so only the
     shadow shows. The clean page has the shadow only.
137. A class that makes a part rise sets `transform`. A part that is moved by `transform` itself (the gallery
     row) must not get that class: wrap it or leave it out.
138. A variable font file without the optical-size axis draws wider figures at large sizes than the one live
     loads (210 px against 195 px for "15,000" at 66 px). Check `document.fonts` and the width of one word
     before trusting a font file with the right name.
139. Fixes that live makes site-wide for one kind of element (the smaller price figure on phones up to
     430 px, set in the header code) are not in the page's own sheet. When a size differs at one width only,
     look in the page source for a rule that names the element by its inline style.
140. The base theme styles every core Details (padding, a round sign, 18px answers). A component that uses
     Details for something else resets `padding`, `border`, the `::after` sign in both states and the answer's
     margin, each with a selector at least as strong as the base one.

## Round 6, Lean Transformation in 7 Weeks (1.8.19)

`/public-training/lean-transformation-in-7-weeks/` on `page-light`, component `ln`: generator
`scripts/clean/ln.py`, spec `specs/ln.json`, frozen baseline
`/mnt/project-files/parity-baseline/light-ln-2026-12-29/` (84 pictures).

- Parts: `lt-ln-menu`, `lt-ln-hero` (words, the drawing `hri/svg`, a strip of facts), `lt-ln-quote` (core
  Quote), `lt-ln-pain` (five `hri/step` jobs as plain lists + four waste cards), `lt-ln-clients` (core
  Gallery), `lt-ln-framework` (terms list + the "house"), `lt-ln-journey` (three `hri/step` phases, a core
  Details with the daily table as a list), `lt-ln-reviews` (core Gallery of clip covers + three core Quotes),
  `lt-ln-who`, `lt-ln-coach` (four trainers + the guest card), `lt-ln-gallery` (core Gallery), `lt-ln-price`
  (plain text + the class dates block), `lt-ln-faq` (Details), `lt-ln-band`, `lt-ln-fabs`, `lt-ln-form` (the
  enquiry form `hri/lead-form`). 376 blocks, 33 groups (9%), 0 invalid.
- Script `assets/js/light/ln.js`: the "one job" picture (tabs per business, three phases on a timer, a pause
  button) is drawn from the five plain lists; the clip row and the photo row move by buttons (the photo row
  also by itself); the seat counter works out the price from the numbers in the rule paragraph; parts rise
  into view; every link to `#ln-ask` opens the form as a dialog; the page menu is told the height of the
  site header. Without the script the page shows the five jobs as lists and every photo.
- New font: Archivo italic 700 (OFL) in `assets/fonts/archivo/`.
- `h1` is only the English title; live's claim line inside its `h1` is a paragraph here.
- Local against frozen live, 84 pictures: every size equal except the form (exception 1: 10 px, 8 px on a
  phone); 12 identical, 57 within live's own repeat noise. What stays above it: photographs under
  exception 7 (clip covers, the photo row), corner pixels of the three phase photos, text edges of a few
  hundred pixels in the "one job" picture and the tablet facts strip.
- Styles: 6.7 KB shared + 36.5 KB for the component, against 59.0 KB before. Not halved: the page has
  fourteen parts that share little.
- The phone baseline was taken twice. The first set had live's bottom bar on every picture because the
  page's own `display: flex !important` beat the harness's hide rule; the spec now hides it with a stronger
  selector (`html body #lean .mbar`).
- Harness: `shot.py` no longer treats hand-numbered photos (`trainer-1.webp` … `trainer-4.webp`) as sizes of
  one photo when it serves live's pictures to the clean page.

Lessons:

141. A page drawn by its own template script can differ from the theme's defaults in the basics: here
     `box-sizing: border-box` everywhere, 20px / 300 body text, and `b`/`strong` as `bolder` (400 inside 300
     text, 700 inside 500). Read the computed basics of three elements before writing the first rule.
142. An inline `svg` inside a card sits on a text line and adds the line's descent under it. Keep it inline
     when live does; `display: block` changes the card's height by a few pixels.
143. A part that is moved off its own box with `transform` (a row of photos) never counts as "in view" for an
     observer on the part itself, and a rise class on it removes the transform. Leave moving rows and decor
     drawings out of the rise.
144. Core Gallery draws a blurred strip under every caption (`figure:has(figcaption)::before`). A gallery
     that shows captions elsewhere switches that strip off.
145. A row gap on a grid that also holds the heading and the intro adds the gap to them too. Put the gap on
     the cards (margin) when live's grid holds the cards only.
146. A grid child with an explicit `grid-column: 2` makes a second column again after the phone rule has set
     one column. Reset the child's column in the same media rule.
147. Before freezing a baseline, look at one phone picture for overlays. A hide rule in the harness loses to
     a page rule with `!important` and the same weight that comes later in the document.
148. The editor check types into the page and saves. Import the page again before the next capture.

## Round 6, The New Manager (1.8.20)

`/public-training/professional-brand-new-manager/` (live root `#nmx`, an Elementor page with its own rules and
script). Generator `python3 scripts/clean/nm.py`, component `nm` (`lt-nm-*`), script `assets/js/light/nm.js`,
spec `scripts/parity/specs/nm.json` (page name `new-manager`), baseline `light-nm-2026-12-29` (62 pictures).

Result on the local site against frozen live: all 62 pictures have live's size at 1440, 768 and 390.
246 blocks, 18 groups (7%), 0 invalid; the editor check passes. Styles 7.1 + 37.7 KB against 50.3 KB of page
rules on live (not halved).

What is left, all looked at:

- Outcomes, second choice at 1440: the names in the four quarters are drawn half a pixel apart although their
  boxes agree to 1/64 px.
- A turned problem card at 768 and 390: the text on the back is drawn a fraction of a pixel apart; boxes and
  text styles are identical. Both sides turn the card in 3D.
- Hero photo, heading edges, arrow icons: a few hundred edge pixels.
- The four video covers are blank on both sides in the container (the picture host is blocked there).
- The enquiry card at the end is a working form here; live shows a drawing of one.

Lessons:

149. A page can have no italic file for its serif: live leans the upright file. Use the "Fraunces Leaned" face
     for every serif on such a page, and read which elements live marks as Thai (`hri-th`): those are Plex 300.
150. Live's line icons keep a 1.5 px line at any size. A mask icon needs `stroke-width = 1.5 x 24 / size`.
151. The svg helper drops `style`. Carry what a drawing needs as attributes first (line opacity, dash lengths,
     the step of a delay, which labels are dark and get no shadow).
152. A card that turns must rest on `transform: none`. Any transform at rest moves its text by a fraction of
     a pixel.
153. `row-gap` on a grid that also holds the head rows opens gaps between the head rows. Give the second row
     of items a margin.
154. A script that wraps children in a new box changes `nth-of-type` for the boxes after it. Count from the
     end, or from a class.
155. Read a hover from the picture, not from the page's own rule: a site-wide rule can win. The day letters
     lift 6 px with a teal line although the page asks for a coral one.
156. A state that waits for a drawing to finish needs a wait as long as the drawing (3.4 s here). The
     baseline picture of that state was frozen again with the longer wait.
157. Phone-only behaviour that live builds by script (a pinned drawing, cards that turn at 60% of the screen,
     a small sticky square over a list of all outcomes) is built the same way, below 768 px only.
158. Borders between cells that wrap differ per width: check which rows carry the top line at each width.

## Round 7, Negotiation Mastery (1.8.21)

`/public-training/negotiation-mastery/` (live root `#nm4`, an Elementor page with its own rules and script).
Generator `python3 scripts/clean/ng.py`, component `ng` (`lt-ng-*`), script `assets/js/light/ng.js`, spec
`scripts/parity/specs/ng.json` (page name `negotiation`), baseline `light-ng-2026-12-29` (75 pictures).

Result on the local site against frozen live: every picture has live's size at 1440, 768 and 390 except the
form (no reCAPTCHA note row, exception 1). 313 blocks, 21 groups (7%), 0 invalid; the editor check passes.
Styles 10.3 + 55.1 KB against about 60 KB of page rules on live: larger, not halved (exception 11).

What is left, all looked at:

- Hovered teal buttons: on live the label turns teal too and vanishes. Not copied, the label stays white.
- The coach photo (Thai file name) and the video covers do not load on the local site: judge on staging.
- The form puts the cursor in the first field, so its ring shows; the early-bird line is hidden because the
  date has passed, as on live.
- Drawn icons, the turned stamp and the moving dots of the ninth skill: a few hundred edge pixels.
- `h1` is only the English title, the Thai line under it is a paragraph. Live's hidden gallery is left out.

Lessons:

159. Live links can be `display: contents`: they have no box, so hover the text or the button around them.
160. A button with an endless glow never counts as stable: the harness scrolls to it by script.
161. `p:not([class])` never matches, blocks carry their own class. Use `p:not([class*="lt-ng-"])`, and keep
     the component prefix out of classes a script adds (`is-rise`, not `lt-ng-rise`).
162. A regex for `<b>` also matches `<br>`. Ask for a space or `>` after the letter.
163. The base theme draws its own marker on every Details summary: override it in the component.
164. Live's shared icon variables have their own line widths (2, arrow 2.2): read them, do not assume 1.5.
165. A row that is hidden when the page loads never meets the screen, so its entrance never starts. Mark it as
     arrived when it is shown.
166. A rule shared by two icon kinds took a `position: relative` meant for one, and the other icon vanished in
     all widths. The picture diff showed it as 14 x 14 clusters: look at small clusters too.
167. Gradient words over two lines need `box-decoration-break: clone`, headings `text-wrap: balance`.
168. Heights off by a few hundredths move every later section across a pixel edge. Compare section offsets to
     two decimals before chasing one-pixel text shifts.
169. Hide rules in a spec must beat live's `!important` ones: live's bottom bar sat on every phone picture
     until the selector was made stronger. The phone baseline was frozen again.

## Round 7, Oxygen Leadership (1.8.22)

`/public-training/oxygen-leadership/` (live root `#o2`, an Elementor page with its own rules and script).
Generator `python3 scripts/clean/ox.py`, component `ox` (`lt-ox-*`), script `assets/js/light/ox.js`, spec
`scripts/parity/specs/ox.json` (page name `oxygen`), baseline `light-ox-2026-12-29` (77 pictures).

Result on the local site against frozen live: every picture has live's size at 1440, 768 and 390 except the
form (no reCAPTCHA note row, exception 1). 388 blocks, 25 groups (6%), 0 invalid; the editor check passes.
Styles 7.3 + 57 KB against about 68 KB of page rules on live: not halved (exception 11).

`split_css.py` now also gives a component the rules that name it as `[class*="lt-ox-"]`; they used to land in the
shared `light.css`, which every light page loads. Shared file: 13.8 → 7.3 KB minified.

What is left, all looked at:

- The ₂ of "O₂ LEVEL" comes from another font file on live; the letter O on the coach's ball: edge pixels.
- Video covers do not load in the container: judge on staging.
- The early-bird clock ends as 9 January begins, as on live, although the sentence says "within 9 January".
- The photo row and the gradients of the hero and price bands: weak differences only.

The same change puts the ring behind the coach photo on Negotiation Mastery and moves that photo to live's
crop (`object-position: center 20%`), both seen only on staging where the photo loads.

Lessons:

170. The thing that sticks can be a parent. Live's page menu stayed pinned on the first baseline because the
     spec released the bar inside it. Look at one picture per width before trusting a new baseline.
171. The entrance effect ends on `transform: none`. Leave out elements that need their own transform (the row).
172. `p { margin: 0 }` beats `margin: auto` centring set with fewer classes. Centre with `justify-items`.
173. Live's grids wrap by `minmax()`, so sections collapse at different widths (1087, 995, 831 px here). Read the
     minimum of each grid instead of using one tablet width.
174. English lines leave Fraunces under 34 px on live, on this page too: the quote is Plex italic below 895 px.
175. A picture that fails to load locally hides mistakes around it (crop, ring behind it). Capture on staging
     before calling such a section done.
176. Look at the floating buttons by hand: the harness hides them, so no picture shows their inside.

## Client edits on live after the baseline (1.8.23)

The pictures and the frozen markup show live as of 27 to 29 Dec 2026. On 29 Dec 2026 the client moved the office
address on live (footer, Contact, Privacy). The Thai address was carried over: `hri_company_defaults()` (footer and
structured data), `contact-us.html`, `privacy-notice.html`, and `LIVE_EDITS` in `scripts/clean/light.py` so that a
rebuild keeps it. The frozen pictures still show the old address, so those three places differ from them on purpose.
Read the edit log in live's wp-admin again before go-live. English and Japanese texts were left alone.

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
