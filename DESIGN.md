---
name: 月影工坊 · 铝型材夜航图录
description: Nocturnal precision-engineering atelier ledger for modular aluminum-extrusion furniture archives, pairing moonlit blue-slate chambers, brushed saffron-brass hairlines, and continuous-stroke die-cut cream-parchment fabrication tickets.
colors:
  brass: "#c89b4d"
  brass-bright: "#ddb56b"
  brass-dim: "rgba(200, 155, 77, 0.36)"
  brass-plaque-ink: "#161a1e"
  parchment: "#e5dac1"
  parchment-ink: "#171e29"
  status-ok: "#52c97a"
  danger-warn: "#d85745"
  danger-stamp: "#b83b2d"
  bg-midnight: "#0d161e"
  bg-rail: "#111a22"
  bg-panel-right: "#151d24"
  bg-ticket-slate: "#1d2730"
  bg-well: "#0b131a"
  ink-moon: "#eae3d2"
  ink-body: "#cbd3dd"
  ink-muted: "#9ba8b4"
typography:
  display:
    fontFamily: "'Noto Serif SC', 'Songti SC', serif"
    fontSize: "3.274cqw"
    fontWeight: 700
    lineHeight: 1.16
    letterSpacing: "0.015em"
  headline:
    fontFamily: "'Noto Serif SC', 'Songti SC', serif"
    fontSize: "clamp(1.75rem, 2.5vw, 2.35rem)"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "0.02em"
  title:
    fontFamily: "'Noto Serif SC', 'Songti SC', serif"
    fontSize: "1.42rem"
    fontWeight: 600
    lineHeight: 1.24
    letterSpacing: "0.02em"
  body:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif"
    fontSize: "0.94rem"
    fontWeight: 400
    lineHeight: 1.6
    letterSpacing: "normal"
  mono:
    fontFamily: "'Fira Code', ui-monospace, SFMono-Regular, monospace"
    fontSize: "0.84rem"
    fontWeight: 500
    lineHeight: 1.5
    letterSpacing: "0.03em"
  label:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif"
    fontSize: "0.8rem"
    fontWeight: 500
    lineHeight: 1.4
    letterSpacing: "0.04em"
rounded:
  none: "0px"
  xs: "3px"
  sm: "4px"
  md: "5px"
  lg: "6px"
  xl: "8px"
  full: "999px"
spacing:
  xs: "0.35rem"
  sm: "0.75rem"
  md: "1rem"
  lg: "1.5rem"
  xl: "3rem"
  gutter: "clamp(1.25rem, 3.6vw, 3.25rem)"
components:
  button-brass-plaque:
    backgroundColor: "{colors.brass}"
    textColor: "{colors.brass-plaque-ink}"
    typography: "{typography.body}"
    rounded: "{rounded.none}"
    padding: "0.5rem 1.2rem"
    height: "42px"
  button-brass-plaque-hover:
    backgroundColor: "{colors.brass-bright}"
    textColor: "{colors.brass-plaque-ink}"
  button-outline:
    backgroundColor: "rgba(22, 32, 46, 0.72)"
    textColor: "{colors.ink-moon}"
    typography: "{typography.body}"
    rounded: "{rounded.sm}"
    padding: "0.5rem 0.95rem"
    height: "40px"
  button-outline-hover:
    backgroundColor: "rgba(200, 155, 77, 0.14)"
    textColor: "#fff6e2"
  button-sku-copy:
    backgroundColor: "rgba(200, 155, 77, 0.08)"
    textColor: "#efe2c4"
    typography: "{typography.mono}"
    rounded: "{rounded.xs}"
    padding: "0.18rem 0.5rem"
    height: "28px"
  ticket-archival:
    backgroundColor: "{colors.bg-ticket-slate}"
    textColor: "{colors.ink-moon}"
    rounded: "{rounded.none}"
    padding: "0.8rem 0.95rem"
  ticket-archival-stub:
    backgroundColor: "{colors.parchment}"
    textColor: "{colors.parchment-ink}"
    typography: "{typography.mono}"
    width: "21.7%"
  card-chamber:
    backgroundColor: "{colors.bg-rail}"
    textColor: "{colors.ink-body}"
    rounded: "{rounded.lg}"
    padding: "1.45rem 1.6rem"
  input-filter:
    backgroundColor: "{colors.bg-midnight}"
    textColor: "{colors.ink-moon}"
    typography: "{typography.body}"
    rounded: "{rounded.sm}"
    padding: "0.45rem 0.75rem"
    height: "40px"
  nav-rail-link:
    backgroundColor: "transparent"
    textColor: "#dce0da"
    rounded: "{rounded.none}"
    padding: "0 0.85cqw"
  nav-rail-link-active:
    backgroundColor: "rgba(24, 42, 42, 0.96)"
    textColor: "{colors.brass-bright}"
  caution-banner:
    backgroundColor: "rgba(54, 21, 21, 0.58)"
    textColor: "#f4d6cf"
    rounded: "{rounded.sm}"
    padding: "0.85rem 1.1rem"
  dialog-lightbox:
    backgroundColor: "#101a21"
    textColor: "{colors.ink-moon}"
    rounded: "{rounded.xl}"
    padding: "1.15rem 1.3rem 1.25rem"
---

# Design System: 月影工坊 · 铝型材夜航图录

## Overview

**Creative North Star: "The Nocturnal Precision Atelier Ledger"**

This system frames fabrication-ready aluminum-extrusion furniture not as decorative moodboard photography, but as a midnight drafting-room archive where physical CAD assemblies, millimeter tolerances, and direct-upload manufacturing files hold visual authority. Deep blue-teal midnight grounds recede behind gridded exhibition bays, gilded double-hairline brass chambers, and continuous-stroke die-cut cream-parchment fabrication tickets—borrowing the tactile rigor of optical vernier instruments and workshop job chits while staying calm, scannable, and zero-dependency offline HTML/CSS.

Information density is purposefully high yet compartmented: every number is real, tabular, and verifiable (envelope dimensions, extrusion bar counts, machining ops, JLCFA SKUs, and tax-inclusive pricing). The shipped build intentionally settles slightly warmer in light ink (`#eae3d2`) and cooler teal-slate in dark ground (`#0d161e`) than the initial directional brief (`#E6EDF5` on `#0D1420`) so brushed anodized aluminum renders, birch plywood tones, and warm 3000K LED canopies pop cleanly without glare. It explicitly rejects light generic SaaS portfolio cards, neon-cyberpunk CAD glows, decorative eyebrow pills above headlines, and fabricated placeholder projects—planned future furniture pieces (`02+`) live honestly inside dashed recessed reserve bays.

**Key Characteristics:**
- Nocturnal blue-slate layered chambers (`#0d161e` to `#1d2730`) gridded with faint architectural hairlines, reserving bright gilded brass corner brackets for primary navigation and archival work chambers while keeping the right ticket column framed in subtle slate hairlines.
- Warm saffron-brass (`#c89b4d` / `#ddb56b`) reserved for precision instruments, active navigation geometry, and concave-notched beveled primary plaques.
- Continuous-stroke die-cut archival fabrication tickets (SVG data-URI backgrounds) uniting 45° chamfered right corners, concave semicircular tear-seam bites, and parabolic scalloped parchment tear-off stubs (`#e5dac1`) against dark slate data bodies.
- High-contrast crimson-vermilion safety stamps (`#b83b2d` / `#d85745`) locked exclusively to deprecated-4040 ordering warnings and screw-length pitfall guards.
- Zero-build static architecture using self-hosted variable fonts (`Noto Serif SC`, `Fira Code`), native `<dialog>` lightbox and `<popover>` menus, and container-query responsive ledger tables.

## Colors

A disciplined dark-mode workshop palette built on cool lunar blue-slate grounds (hue ~245°–246°) balanced against warm brushed saffron-brass instruments and parchment stubs (hue ~79°–88°), with emerald and crimson strictly sequestered to engineering verification and ordering safety.

### Primary
- **Brushed Saffron Brass** (`#c89b4d`): Signature workshop accent for double-hairline frames, corner brackets, section heading diamonds, beveled primary CTA fill gradient (`#d4a75c` → `#c49449` → `#b18038`), hover ticket perimeter strokes, and version tags.
- **Illuminated Brass Highlight** (`#ddb56b`): Active state and focal highlight—used for keyboard `:focus-visible` outlines, active navigation/tab indicators, interactive hover links, highlighted currency totals, and caret color.
- **Muted Brass Hairline** (`rgba(200, 155, 77, 0.36)`): Structural divider seams separating the navigation rail, exhibition stage, ticket panel, sticky mobile header, and below-the-fold archive bands.
- **Engraved Brass Ink** (`#161a1e`): High-contrast dark ink set exclusively on solid brushed-brass plaque buttons (`#14191e` on compact plaques) to maintain crisp legibility.

### Secondary
- **Archival Ticket Parchment** (`#e5dac1`): Warm cream paper stock for the die-cut tear-off stub on every downloadable production ticket (rendered inside the continuous-stroke SVG background as `#eee3cc` → `#e0d3b6` → `#d2c2a0` with a warm sepia `rgba(116, 96, 64, 0.45)` outline).
- **Archival Stub Ink** (`#171e29`): Deep slate-black ink printed on parchment ticket stubs (`#182028` on hero stubs, `#171f27` on ledger stubs, and skip-link focus badge) for high-contrast format codes (`STEP`, `DXF`, `XLSX`, `HTML`).

### Tertiary
- **Zero-Clash Verification Emerald** (`#52c97a`): Single-purpose engineering pass signal—used for the live verification dot (`v2.3 零碰撞 · 751 件`), verified build stamps, and `aria-pressed="true"` active piece selectors.
- **Fabrication Caution Crimson** (`#d85745`): Border and badge outline for persistent anti-mixing warnings (deprecated 4040 / P01–P06 drafts) and screw-bottoming mechanical pitfall alerts, paired with dark crimson-tinted backgrounds (`rgba(54, 21, 21, 0.58)`–`rgba(62, 22, 22, 0.62)`) and pale blush text (`#f4d6cf` / `#ffe3dc`).
- **Deprecated Stamp Vermilion** (`#b83b2d`): Solid ink-stamp fill reserved strictly for the "防混单警示" and "严禁混单" safety tags.

### Neutral
- **Midnight Blueprint Canvas** (`#0d161e`): Deepest primary page ground, scrollbar track, and recessed search/select input fill. Inside the hero exhibition stage, it transitions softly through teal-slate radial illumination (`#101e23` → `#142227`).
- **Atelier Rail Slate** (`#111a22`): Primary structural container surface for the left navigation rail, roster cards, gallery tiles, materials strip, tab panel surfaces, extension steps, and mobile popover menu.
- **Archival Panel Slate** (`#151d24`): Slightly lifted cool slate surface for the right archival ticket column (`#151d24` → `#121b22`), inset by subtle slate hairlines (`rgba(154, 168, 180, 0.24)` / `rgba(154, 168, 180, 0.1)`).
- **Ticket Chamber Slate** (`#1d2730`): Resting slate surface stop for hero die-cut ticket bodies (`#1d2730` → `#161f27`, stroked with `#5e6f7d`; `#1b252e` → `#151e26` with `#586977` stroke in the below-fold 12-file ledger grid; lifts to `#222f39` / `#212e38` with `#c89b4d` stroke on hover).
- **Recessed Plate Well** (`#0b131a`): Deepest negative-space well behind CAD render thumbnails, lightbox stage (`#0a1019`), repository tree chamber (`#0b131b`), and footer colophon (`#0a1219`). Note: technical 2D line drawings (`.is-blueprint`) intentionally use an off-white drafting paper well (`#f5f2eb`) so black CAD dimensions remain legible.
- **Warm Moon-Parchment Ink** (`#eae3d2`): Primary display and heading ink (`#efe8d8` on hero `h1`), card titles, table headers, and active metric readouts.
- **Silver-Slate Body Ink** (`#cbd3dd`): Default long-form copy, descriptions, lightbox captions, and data table cell text.
- **Blueprint Metadata Muted** (`#9ba8b4`): Secondary metadata, table column prefixes on narrow cards, planned-slot copy, form labels, and footer subtext.

### Named Rules
**The Saffron Brass Restraint Rule.** Solid brushed brass fills (`#c89b4d` / `#ddb56b`) belong exclusively to primary launch actions (3D tutorial CTA, batch BOM copy) and micro-ornaments (8px heading diamonds, 1.5px corner brackets, active indicators). Never flood structural containers or backgrounds with solid gold.

**The Crimson Safety Reserve Rule.** Vermilion and crimson (`#b83b2d` / `#d85745`) are strictly reserved for fabrication hazard warnings—incompatible archived 4040 files and screw-length bottoming guards. Never reuse red for decorative accents, sales callouts, or secondary buttons.

**The Warm-Parchment / Cool-Slate Polarity Rule.** Every physical manufacturing artifact ticket pairs a warm parchment stub (`#e5dac1` with `#171e29` ink) against a cool dark slate body (`#1d2730` with `#eae3d2` ink), visually separating file format identity from descriptive metadata while keeping planned empty slots (`SLOT 02+`) recessed in muted translucent slate with dashed strokes and no parchment fill.

## Typography

**Display Font:** `'Noto Serif SC', 'Songti SC', serif` (self-hosted variable WOFF2, weights `200–900`)
**Body Font:** `-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif`
**Label / Mono Font:** `'Fira Code', ui-monospace, SFMono-Regular, monospace` (self-hosted variable TTF, weights `300–700`) for all SKUs, dimensions, currencies, cut lengths, and directory paths; system Chinese sans for compact UI labels. *(Note: `'Cinzel'` is bundled locally in `assets/fonts/Cinzel-Variable.ttf` and declared as `--font-latin`, but is currently reserved and unapplied in active stylesheets.)*

**Character:** Editorial Songti display serifs lend bookish archival gravity to Chinese piece titles and section headings, while crisp system sans keeps dense fabrication prose legible at small sizes and `Fira Code` with global `font-variant-numeric: tabular-nums` aligns millimeter tolerances, quantities, and RMB pricing with machine precision.

### Hierarchy
- **Display** (`700`, `3.274cqw` on desktop hero; `clamp(1.85rem, 7.6vw, 2.55rem)` below `960px`, line-height `1.16`, tracking `0.015em`): Monumental piece title (`01 咖啡角置物架`) on the exhibition stage in warm moon-white (`#efe8d8`), leading directly into the two-line verified spec block (`981.9×460×1465 mm · 3030/2020 欧标` / `嘉立创 ¥1,015.27 · v2.3`) with no eyebrow pill above it.
- **Headline** (`600`, `clamp(1.75rem, 2.5vw, 2.35rem)`, line-height `1.2`, tracking `0.02em`, `text-wrap: balance`): Below-the-fold archive band titles paired with an 8px rotated brass diamond marker.
- **Title** (`600`, `1.42rem` built roster card / `1.22rem` lightbox / `1.12rem` planned slot / `1.66cqw` desktop ticket panel, line-height `1.24`): Container titles, studio wordmark (`2.38cqw` desktop / `1.18rem` mobile), and dialog headers.
- **Body** (`400`, `0.92rem–0.94rem` prose, `0.86rem–0.88rem` tables and caution copy, line-height `1.55–1.6`, max measure `68ch–72ch`): Descriptions, panel leads, BOM names, and fabrication instructions.
- **Mono / Technical Readout** (`500–700`, `0.78rem–1rem` below fold / `0.78cqw–1.15cqw` hero with `max(11px, ...)` legibility floors, line-height `1.5`): Millimeter envelopes, cut lengths (`mm`), JLCFA SKUs (`TXCK-H6-3030`), RMB prices (`¥1,015.27`), slot indices (`SLOT 02`), and repository trees.
- **Label** (`500–600`, `0.74rem–0.84rem`, line-height `1.4`, tracking `0.03em–0.14em`): Metric definitions (`dt`), form field labels, gallery angle tags, status meta, and English archive sub-labels (`ARCHIVAL TICKETS`).

### Named Rules
**The Tabular Millimeter Rule.** Apply `font-variant-numeric: tabular-nums` globally and set every physical dimension, JLCFA SKU, part count, and tax-inclusive RMB subtotal in `Fira Code` right-aligned inside numeric table columns so vertically stacked specs scan without horizontal jitter.

**The Bilingual Role Split Rule.** Reserve `Noto Serif SC` strictly for archival identity and structural headings (`h1`, `h2`, `h3`, studio wordmark, lightbox title). Set interactive controls, dense table descriptions, and bilingual labels in system Chinese sans so CJK readability stays crisp across macOS, Windows, and mobile screens.

## Layout

Desktop (`>= 960px`) opens with an edge-to-edge, proportion-locked three-column exhibition stage (`aspect-ratio: 1344 / 756`, `container-type: inline-size`) where typography and ornament scale cohesively via `cqw` units:
- **Left Brass Navigation Rail (`15.48%` width)**: Gilded double-hairline frame with corner brackets holding the studio wordmark, vernier caliper emblem, 5 vertical archive anchors, and bottom live verification status box.
- **Center Exhibition Chamber (`62.79%` width)**: Subtle dual-scale architectural grid (`3.30cqw` major / `1.10cqw` minor lines in faint slate-teal), four corner brass calibration crosshairs (`1.1cqw`), left-aligned piece title, two-line verified spec readout (`981.9×460×1465 mm · 3030/2020 欧标` / `嘉立创 ¥1,015.27 · v2.3`), beveled CTA plaque, bottom-left millimeter scale ruler, and oversized transparent CAD assembly cutout paired with orthographic `1465 mm` / `981.9 mm` / `460 mm` callouts.
- **Right Archival Ticket Rack (`21.73%` width)**: Quiet slate double-hairline inner frame (no bright corner brackets), ray-flanked `图纸与清单` / `ARCHIVAL TICKETS` header underscored by a delicate dotted hairline divider (`•─────────•`), and stacked continuous-stroke die-cut quick-download tickets (`STEP`, `DXF`, `XLSX`) above a dashed `SLOT 02` reserve bay.

Below the fold, `.atelier-flow` transitions to a centered `max-inline-size: 1380px` editorial archive with fluid horizontal gutters (`clamp(1.25rem, 3.6vw, 3.25rem)`) and hairline-separated bands (`padding-top: clamp(3rem, 4.8vw, 4.25rem)`, `padding-bottom: clamp(2.5rem, 4.2vw, 3.5rem)`):
- **Roster Grid**: 4-column CSS Grid (`gap: 1.1rem`) where built furniture spans full width (`grid-column: 1 / -1`, split `minmax(280px, 38%) 1fr`) above 4 dashed planned-slot cards.
- **Materials & Render Contact Sheet**: 5-column horizontal materials swatch strip followed by an asymmetric 12-column gallery (`gap: 1.05rem`) giving the 2 hero renders `span 6` (`16 / 10`) and 8 detail renders `span 3` (`4 / 3`).
- **Production Ledger**: Persistent caution strip, single-row horizontally scrollable tablist, 3-column die-cut ticket grid (`gap: 0.95rem`), and scrollable container-query tables (`max-block-size: min(560px, 72vh)`).
- **Extension Blueprint**: Asymmetric 2-column split (`1.12fr` directory tree chamber / `1fr` numbered extension steps, `gap: 1.35rem`).

**Responsive Breakpoints:**
- **`<= 1120px` (Tablet)**: Roster drops to 2 columns; materials strip converts to 2 columns (5th item spanning full width); ledger tickets drop to 2 columns; extension blueprint stacks to 1 column.
- **`<= 959px` (Compact / Mobile Header)**: Left desktop rail hides; sticky translucent mobile header (`backdrop-filter: blur(10px)`) with native Popover menu appears; hero stage releases its fixed `16:9` lock into a vertical stack (hiding orthographic dimension callouts and scale ruler), followed by a 2-column ticket rack (`grid-template-columns: 23.44% 1fr` matching the SVG stub split) and 2-column render grid.
- **`<= 600px` (Narrow Mobile & Table Container Query)**: Ticket rack, roster, materials strip, gallery, and ledger tickets collapse to 1 column; inside `.table-wrapper`, `@container (width < 600px)` transforms wide data tables into labeled vertical cards with sticky row-index headers.
- **Coarse Pointer & Forced Colors**: `@media (pointer: coarse)` enforces `min-block-size: 44px` on all interactive buttons, tabs, SKU chips, and footer links; `@media (forced-colors: active)` restores `1px solid CanvasText` frames and `Highlight` active tab rules.

## Elevation & Depth

This system uses **tonal slate layering and precision hairline framing** at rest rather than pervasive card drop-shadows. Surfaces step subtly in luminance from recessed wells (`#0b131a`) to midnight canvas (`#0d161e`) to framed slate chambers (`#111a22` / `#151d24`) and interactive ticket bodies (`#1d2730`). Shadows appear selectively in three places: grounding physical hero objects (the floating aluminum rack plate and beveled brass CTA), subtly lifting hero die-cut tickets (`drop-shadow(0 4px 10px ...)` while `SLOT 02` and below-fold ledger tickets sit flush), and separating transient top-layer UI (native `<dialog>` lightbox, mobile popover menu, and copy toast).

### Shadow Vocabulary
- **Hero CAD Plate Grounding** (`filter: drop-shadow(0 18px 26px rgba(0, 0, 0, 0.56))` paired with an elliptical floor contact gradient): Grounds the transparent-cutout aluminum rack onto the gridded nocturnal stage.
- **Beveled Brass Plaque Lift** (`filter: drop-shadow(0 8px 18px rgba(0, 0, 0, 0.42))`; hover `brightness(1.07) drop-shadow(0 12px 24px rgba(0, 0, 0, 0.5))`): Gives tactile metallic thickness to the hero launch CTA.
- **Hero Ticket Subtle Lift** (`filter: drop-shadow(0 4px 10px rgba(0, 0, 0, 0.26))`; hover `drop-shadow(0 6px 14px rgba(0, 0, 0, 0.36))`): Lightly floats filled quick-download tickets in the right hero column while `SLOT 02` uses `filter: none`.
- **Copy Toast Float** (`box-shadow: 0 12px 28px rgba(0, 0, 0, 0.5)`): Separates temporary bottom-right clipboard feedback above ledger tables.
- **Mobile Popover Menu Elevation** (`box-shadow: 0 18px 42px rgba(0, 0, 0, 0.62)`): Lifts the anchored mobile navigation sheet over scrolled content.
- **Modal Lightbox Depth** (`box-shadow: 0 24px 64px rgba(0, 0, 0, 0.65)` over `backdrop-filter: blur(4px)` and `rgba(6, 10, 17, 0.84)`): Isolates high-resolution CAD render inspection from the page.

### Named Rules
**The Framed-Not-Floated Rule.** Standard cards, panels, tables, and archive bands sit flush on the midnight plane and establish hierarchy through tonal shifts (`#0d161e` → `#111a22` → `#1d2730`) and 1px hairlines—never generic ambient box-shadows.

**The Top-Layer Backdrop Rule.** Deep drop-shadows (`>= 28px` blur) and backdrop blurs (`4px–10px`) belong exclusively to floating top-layer elements (modal lightbox, anchored popover menu, sticky mobile header, toast) and the hero CAD plate.

## Shapes

The geometry evokes machined aluminum extrusions, engraved brass nameplates, and perforated shop job tickets:
- **Tight Technical Radius Ladder**: Sharp and disciplined—`0px` on die-cut tickets and structural rails, `3px` on micro-tags/badges/SKU buttons, `4px` on outline controls/inputs/tab panels/caution strips, `5px` on data tables/alerts/archive rows/toasts, `6px` on roster cards/gallery tiles/popovers, `8px` on the modal lightbox, and `999px` only on compact numeric tab-count pills (`50%` on the 7px emerald status dot and 3px header divider end-dots).
- **Gilded Brackets vs. Slate Frame Restraint**: Bright gilded brass L-brackets (`14px × 1.5px` / `2px`) frame the left navigation rail (`.nav-rail`), featured built piece card (`.roster-card.is-built`), tab panel surface (`.panel-surface`), and repository tree chamber (`.blueprint-tree-chamber`). The right archival ticket rack (`.tickets-panel .rail-inner-frame`) omits bright corner brackets and uses subtle slate double hairlines (`rgba(154, 168, 180, 0.24)` / `rgba(154, 168, 180, 0.1)`) plus a delicate dotted hairline divider (`•─────────•`) beneath `ARCHIVAL TICKETS` so the parchment ticket stubs stay focal.
- **Concave-Notched Beveled Plaques**: Primary action buttons (`.hero-cta`, `.btn-brass-sm`) use a 9-slice inline SVG `border-image` with inward concave corner arcs (`9px–10px` radius), bright outer bevel (`#e2bc78`), brushed metallic fill gradient, and dark inner engraved groove (`#593d14`).
- **Continuous-Stroke Die-Cut Archival Tickets**: Every production file ticket (`.ticket-card` at `viewBox="0 0 256 86"`, `.ledger-ticket` at `viewBox="0 0 360 112"`, `preserveAspectRatio="none"`) renders via a continuous-stroke SVG data-URI background combining 45° chamfered right corners (`8px`), semicircular concave tear-seam and left-corner bites (`r=6.5`), parabolic scalloped parchment stub perforation teeth (`q -2.5 3.55 0 7.10` / `q -2.5 3.46 0 6.93`), and an unbroken `1.25px` slate outer stroke (`#5e6f7d` / `#586977`) that shifts cleanly to brushed brass (`#c89b4d`) on hover.
- **Dashed Reserve Bays**: Unbuilt future slots (`SLOT 02+`) switch to continuous dashed geometry—`stroke-dasharray="4 3"` outer path and `stroke-dasharray="3.5 3"` shared vertical tear seam inside the `SLOT 02` SVG ticket (shifting to `#c89b4d` on hover), and `1px dashed` muted borders (`rgba(200, 155, 77, 0.32)`) on planned roster cards—so planned capacity never masquerades as finished inventory.

## Components

Every interactive control emphasizes tactile mechanical clarity—fast `150ms–200ms` transitions, crisp `2px solid #ddb56b` keyboard focus rings (`outline-offset: 3px`), subtle `scale(0.985)` press detents, and full `prefers-reduced-motion: reduce` fallback (`0.01ms` transitions/animations).

### Buttons
- **Concave-Notched Brass Plaque (Primary CTA)**: Engraved metallic nameplate feel; `0px` box radius shaped by 9-slice concave-corner SVG `border-image`, brushed saffron-brass gradient fill (`#d4a75c` → `#b18038`), `#161a1e` bold ink, `42px` min-height (`0.5rem 1.2rem` padding; `31.2% × 7.2%` flanked by 4-point brass stars in the desktop hero). Hover brightens (`1.07`) and lifts `translateY(-1px)`; `:active` presses to `scale(0.985)`.
- **Workshop Outline Button (Secondary)**: Restrained technical control; `4px` radius, `rgba(22, 32, 46, 0.72)` fill, `1px solid rgba(200, 155, 77, 0.48)` border, `#eae3d2` text, `40px` min-height (`0.5rem 0.95rem`). Hover shifts border to `#ddb56b` with `rgba(200, 155, 77, 0.14)` wash; `[aria-pressed="true"]` turns emerald-tinted (`rgba(82, 201, 122, 0.08)` with `#b7ebca` text).
- **Monospace SKU Copy Chip**: Compact inline engineering trigger; `3px` radius, `Fira Code` `0.8rem`, `28px` min-height (`44px` on coarse pointers), `rgba(200, 155, 77, 0.08)` fill with `1px solid rgba(200, 155, 77, 0.34)`, `#efe2c4` ink. Click copies the JLCFA SKU and triggers the bottom-right toast + ARIA live announcement.
- **Caution Action Button**: High-contrast safety shortcut inside the persistent warning strip; `4px` radius, `36px` min-height, `rgba(184, 59, 45, 0.25)` fill, `1px solid rgba(242, 166, 152, 0.58)` border, `#ffe6e0` bold text.

### Navigation
- **Desktop Brass Rail**: Fixed-proportion `15.48%` left column bordered in double brass hairlines with gilded corner brackets. Each link pairs a `1.55cqw` stroked geometric SVG icon (`stroke-width: 1.35`) or monospace code (`02+`) with `#dce0da` text; active state adds a deep teal-slate horizontal gradient (`rgba(24, 42, 42, 0.96)`), bright brass left edge, and four-corner brass tick marks. Anchored at the base by a rounded (`7px`) warm-olive-brass verification status box with a `7px` emerald dot.
- **Mobile Sticky Header & Native Popover Menu (`<= 959px`)**: Translucent sticky bar (`rgba(15, 24, 31, 0.95)`, `blur(10px)`) housing the wordmark and a `40px`-tall menu trigger anchored via CSS `anchor-name` (with unwrapped `inset-block-start: 4.1rem` fallback) to a `[popover="auto"]` dropdown (`6px` radius, `#111a22`, `44px` link rows, smooth `@starting-style` `180ms` fade/slide).
- **Accessible Ledger Tablist**: Horizontally scrollable `role="tablist"` with CSS `scroll(self inline)` edge-fade masks (plus `IntersectionObserver` fallback), `46px` min-height tabs, pill item counts (`999px`), arrow/Home/End keyboard navigation, `hidden="until-found"` panel find-in-page sync, and a `3px solid #ddb56b` bottom indicator (`Highlight` in `forced-colors`).

### Cards / Containers
- **Featured Built Piece Card vs. Planned Reserve Slot**: Built pieces span full grid width in a 2-column split (`#132026` → `#101921`) framed by gilded brass corner brackets, dark render well (`#0b131a`), emerald verification badge, 3-column hairline-bounded metric strip, and primary/secondary actions. Planned slots (`02–05`) drop to compact `1px dashed` muted cards displaying `SLOT XX`, target extrusion series, and `furniture/<slug>/` path.
- **Render Contact Sheet Tiles**: `6px` radius `#111a22` frames with `1px solid rgba(164, 178, 194, 0.24)` border shifting to `#c89b4d` on hover, zoom-in cursor, gentle `scale(1.03)` (`280ms cubic-bezier(0.22, 1, 0.36, 1)`) image zoom, and corner angle tags (`#0d1521` / brass outline). Blueprint drawings switch the image well to `#f5f2eb` with `object-fit: contain`.
- **Materials Swatch Ledger Strip**: Unified `6px` bordered bar divided internally by `1px` brass hairlines; each cell pairs a `14px × 36px` physical material gradient swatch (anodized aluminum, birch plywood, fluted acrylic, dark PET felt) with title and fabrication spec.

### Inputs / Fields
- **Table Filter Search & Select Controls**: Recessed dark inputs (`#0d161e`), `4px` radius, `40px` min-height, `0.45rem 0.75rem` padding, `1px solid rgba(200, 155, 77, 0.34)` border, `#eae3d2` value ink, and `#8897a8` placeholders, stacked under `0.8rem` muted labels inside flexible toolbars with live right-aligned `Fira Code` match counts.

### Die-Cut Archival Fabrication Tickets
- **Signature Artifact Control**: Two-part perforated ticket rendered via a continuous-stroke SVG data-URI background (`viewBox="0 0 256 86"` with `23.44% / 1fr` split in the hero rack; `viewBox="0 0 360 112"` with `21.7% / 1fr` split in the 12-file ledger grid, `preserveAspectRatio="none"`). The left warm cream-parchment stub (`#eee3cc` → `#e0d3b6` → `#d2c2a0`) carries bold format/code metadata (`STEP`, `DXF`, `XLSX`, `HTML`) bounded by parabolic scalloped perforation teeth (`q -2.5 3.55 0 7.10` / `q -2.5 3.46 0 6.93`), meeting the dark slate right body (`#1d2730` → `#161f27` / `#1b252e` → `#151e26`) at top/bottom semicircular concave bites (`r=6.5`) and terminating in 45° chamfered right corners (`8px`). Hover swaps the continuous outer stroke to `#c89b4d` brass, brightens the slate gradient, and nudges `-2px` horizontally (hero rack, with `drop-shadow(0 6px 14px rgba(0,0,0,0.36))`) or `-2px` vertically (ledger grid). The empty `SLOT 02` hero ticket strips parchment fill and drop-shadow, rendering a translucent slate bay traced by a continuous dashed perimeter (`stroke-dasharray="4 3"`) and dashed vertical seam (`stroke-dasharray="3.5 3"`).

### Fabrication Safety Banners, Ledger Tables & Native Modal Lightbox
- **Safety Banners**: Full-width persistent caution strip (`rgba(54, 21, 21, 0.58)`), screw-bottoming alert, and archived-4040 panel banner pair a `#b83b2d` vermilion stamp or crimson badge with readable blush text (`#f4d6cf`) and one-click navigation to the deprecated file ledger.
- **Container-Query Data Tables**: Scrollable `#0e1820` tables with sticky `#16232a` column headers, sticky `#111c23` brass-colored row IDs, machined-row ink brightening, inline SKU copy buttons, and automatic `@container (width < 600px)` collapse into labeled cards.
- **Native `<dialog>` Lightbox & Copy Toast**: `8px` radius `#101a21` modal (`closedby="any"` + Safari pointer fallback, keyboard `ArrowLeft`/`ArrowRight`, `@starting-style` `220ms–260ms` `cubic-bezier(0.16, 1, 0.3, 1)` entry/exit) plus a fixed `5px` brass-bordered toast synced to a visually hidden `aria-live="polite"` region.

## Do's and Don'ts

### Do:
- **Do** frame primary exhibition surfaces with tonal blue-slate layering (`#0d161e`, `#111a22`, `#1d2730`) and 1px hairlines (`rgba(200, 155, 77, 0.36)` on primary rails/bands; `rgba(154, 168, 180, 0.24)` on the right ticket column) rather than ambient card drop-shadows.
- **Do** pair warm cream-parchment stubs (`#e5dac1` with `#171e29` ink) and dark slate bodies (`#1d2730`) exclusively for real downloadable fabrication artifacts, keeping unbuilt reserve slots (`02+`) in muted dashed slate.
- **Do** set every physical measurement, extrusion cut length, JLCFA SKU, and RMB cost in `Fira Code` with `tabular-nums` and right-aligned numeric table columns.
- **Do** isolate deprecated or incompatible revision warnings (such as archived 4040 / P01–P06 files) with crimson-vermilion stamps (`#b83b2d` / `#d85745`) and persistent signposting so makers cannot accidentally mix BOMs.
- **Do** preserve `44px` minimum coarse-pointer touch targets, `2px solid #ddb56b` `:focus-visible` outlines, `forced-colors: active` borders, and `prefers-reduced-motion: reduce` instant fallbacks across every new surface.
- **Do** give 2D dark-line engineering blueprints an off-white drafting paper well (`#f5f2eb`) inside gallery tiles so CAD dimension text remains legible.

### Don't:
- **Don't** replace the dark nocturnal slate workshop with bright white SaaS cards, soft pastel pills, or glowing neon-cyan cyberpunk CAD borders.
- **Don't** flood structural containers with solid saffron-brass backgrounds or place bright brass corner brackets on the right ticket column; reserve gilded corner brackets for `.nav-rail`, featured built piece cards, tab chambers, and repository tree frames.
- **Don't** repurpose crimson/vermilion warning tokens (`#b83b2d` / `#d85745`) for decorative accents, branding, or routine callouts—preserve their immediate safety signal.
- **Don't** fabricate completed furniture cards, fake download counts, or placeholder reviews for upcoming slots (`02+`); represent unbuilt projects honestly in dashed reserve bays until real STEP/DXF/BOM assets exist.
- **Don't** approximate die-cut archival tickets with CSS `clip-path`, `mask-image`, or broken borders; render them via continuous-stroke SVG backgrounds so 45° chamfered corners, concave tear bites, and scalloped parchment perforation seams stay crisply stroked.
- **Don't** introduce third-party runtime CSS frameworks, CDN font links, or external icon libraries that break 100% offline local and GitHub Pages execution.
