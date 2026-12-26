# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Zero-build static HTML / CSS / JavaScript with a data-driven furniture catalog manifest (`data/catalog.js` or JSON) and no external bundler or runtime CDN dependencies. Designed to open cleanly over a local static server or deploy directly to GitHub Pages, consistent with the existing 100% offline standalone 3D assembly tutorial HTML.

## Users

1. **The maker (primary daily user)**: Reviews renders, verifies dimensions and processing specs, downloads DXF/STEP/BOM files to upload directly to JLCFA (嘉立创 FA) or Taobao vendors, and grows the library as new aluminum-extrusion furniture pieces are designed.
2. **DIY builders & open-source furniture makers (sharing audience)**: Browses finished aluminum-extrusion furniture designs, inspects real CAD renders and the interactive 3D assembly tutorial, checks real costs and JLCFA part numbers, and downloads ready-to-fabricate STEP, DXF, PDF, and BOM packages to build or adapt their own piece.

## Product Purpose

Serve as the unified homepage showcase and fabrication archive for an expanding collection of modular aluminum-extrusion furniture projects—starting with **咖啡角置物架 v2.3** (`furniture/coffee-corner/`) and structured so future pieces (desks, TV consoles, rolling carts, shelving racks, workbenches, etc.) slot cleanly into the same directory convention and catalog manifest.

Success means:
- A visitor immediately understands what is built, sees real photorealistic CAD renders and physical specs (dimensions, profile system, verified part counts, real JLCFA tax-inclusive budget), and can launch the interactive 3D modular assembly tutorial or locate any downloadable production file (STEP, DXF, BOM CSV/XLSX/TXT, PDF, Markdown specs) within seconds.
- Clearly distinguishes current production v2.3 fabrication files from archived historical drafts (early 4040 files / retired P01–P06 DXF) so neither the maker nor a DIY builder orders the wrong file.
- Adding a second or tenth piece of furniture requires only adding a subfolder under `furniture/<slug>/` and appending an entry to the catalog data—no rewriting page layout.

## Positioning

Unlike decorative furniture inspiration galleries or vague DIY moodboards, every piece in this archive is a **fabrication-ready engineering build** backed by full-assembly OEM STEP models (zero-clash verified), 1:1 CNC/laser DXF cut files, direct-upload JLCFA BOM spreadsheets, cut-and-tap schedules, and a 100% offline 751-part interactive WebGL2 3D assembly tutorial.

## Operating Context

- **Real fabrication workflow**: Makers design parametric frames in Python (`build123d` / `ezdxf`), export OEM STEP assemblies and 1:1 DXF plates, batch-import BOM `.xlsx`/`.csv`/`.txt` into JLCFA (`www.jlcfa.com` / `xc.jlcfa.com`), and order wood/felt/LED/basket accessories separately.
- **Directory organization**: Refactor the workspace into a multi-furniture repository layout where the root holds the homepage showcase (`index.html`, `styles/`, `scripts/`, `data/`) and each furniture project lives in its own isolated subdirectory (`furniture/coffee-corner/`, with future projects placed alongside under `furniture/<slug>/`).
- **Dual environment**: Viewed both on desktop monitors (inspecting drawings, copying JLCFA SKUs, launching the 3D WebGL viewer, downloading STEP/DXF/XLSX files) and on phones/tablets (browsing projects when sharing links or checking measurements during workshop assembly).

## Capabilities and Constraints

- **Confirmed technical constraints**:
  - Static HTML / CSS / JS, zero build step, works offline / local static HTTP server / GitHub Pages.
  - All links to renders, 3D interactive tutorial HTML, STEP, DXF, PDF, CSV, XLSX, TXT, and Markdown specs must resolve cleanly to real files in `furniture/coffee-corner/`.
  - Must support adding future furniture pieces cleanly through a structured catalog manifest, plus honest handling of the current 1-piece state alongside planned/upcoming slots without fabricating completed projects.
  - Must surface critical fabrication warnings (e.g., do not mix archived 4040 BOM or deprecated 490mm/P01–P06 DXFs with current v2.3 orders).
- **Undecided product facts**:
  - Studio/collection brand name is not yet pinned by the user (an editorial/technical workshop collection name in Chinese/English can be proposed without inventing fake commercial credentials).
  - Exact lineup of future furniture pieces is open (user mentioned they will make other furniture later, such as desks, cabinets, shelves, carts).

## Evidence on Hand

All verified assets for Project #01 **咖啡角置物架 v2.3** (to be moved under `furniture/coffee-corner/`):
- **Interactive 3D Studio**: `output/咖啡角置物架_3D模块化安装教程.html` (100% offline WebGL2, 751/751 OEM parts, 15 modular assembly steps + STEP 3D clash/section/measurement viewer).
- **Photorealistic CAD Renders (10 PNGs in `output/step/`)**:
  - `整机装配预览.png` (full isometric assembly)
  - `抽屉拉开预览.png` (drawers pulled open)
  - `洞洞板灯框亮灯预览.png` (frosted acrylic pegboard & warm LED canopy lit)
  - `左侧毛毡板预览.png` (left PET felt panel)
  - `右侧导轨挂钩.png` (right side J-hooks & slide rails)
  - `左仓层板与侧梁.png` (left bay plywood shelves & side beams)
  - `抽屉连接细节.png` (2020 drawer joint close-up)
  - `抽屉底框与四角固定件.png` (drawer bottom frame & corner brackets)
  - `高前板低侧框_单抽.png` (single 2020 drawer iso)
  - `台面俯视尺寸图.png` (top-down marine plywood tabletop notch dimensions)
- **Production CAD & Drawings**:
  - `output/step/咖啡角置物架_整机装配.step` (86.2 MB, 22 JLCFA OEM part families, envelope `981.9 × 460.0 × 1465.0 mm`)
  - `output/dxf/海洋板台面_异形下料.dxf` (960 × 450 × 18 mm tabletop notch cut)
  - `output/dxf/亚克力洞洞板_510x274_两片同图.dxf` (4 mm acrylic pegboard × 2)
  - `output/pdf/咖啡架抽屉详图.pdf`
- **Fabrication & Purchasing Data**:
  - `output/fabrication/嘉立创FA_BOM批量导入表.xlsx`, `.csv`, `嘉立创FA_文本粘贴导入.txt` (26 standard hardware/fastener SKUs, ¥383.61 tax-incl.)
  - `output/fabrication/型材切料与攻牙.csv` (57 extrusion bars: 33× 3030 `TXCK-H6-3030` 16.558 m + 24× 2020 `TXCJ-H6-2020` 6.630 m; 44 machining ops; ¥603.38 tax-incl.)
  - `output/fabrication/角码节点.csv`
  - `置物架采购分单.md` (verified 2026-12-17 JLCFA tax-incl. subtotal ¥1,015.27 w/ coarse fluted acrylic, or ¥976.83 if basket includes rails)
  - `加工与紧固件.md`, `抽屉单件装配核对.md`
- **Parametric CAD source**: `cad/assembly.py`, `cad/flat_parts.py`, `cad/hardware.py`, `cad/oem_loader.py`, `cad/build_tutorial.py`, `cad/oem_jlcfa/*.step` (22 OEM STEP files).
- **Archived / deprecated files (must be labeled as archived, never mixed into v2.3 ordering)**: `设计说明.md` (early 4040 draft), `采购BOM.csv`, `抽屉采购BOM.csv`, `咖啡架.dxf`, `咖啡架正视图.svg`, `装配示意.svg`, `装配预览.png`, `抽屉总装.step`, `抽屉板件与总装.dxf`, `output/dxf/亚克力洞洞板_490x274_两片同图.dxf`, `output/dxf/连接板件_P01-P06_按厚度分层.dxf`.
- **Absences not to fabricate**: No completed second furniture project yet, no fake customer testimonials, no fabricated download counts or sales metrics.

## Product Principles

1. **Real engineering artifacts lead**: Lead with actual CAD renders, verified dimensions, OEM part counts, and direct links to 3D interactive assembly and downloadable STEP/DXF/BOM packages.
2. **Zero-ambiguity fabrication safety**: Production-ready v2.3 files are unmistakable and separated from archived/deprecated drafts so makers never cut or order obsolete parts.
3. **Built to grow from 1 to N pieces**: Every layout structure and data contract treats the coffee rack as Piece #01 in an open, growing modular furniture catalog—never hardcoding a one-off page that breaks when Piece #02 arrives.
4. **Offline-first, zero-friction utility**: Works cleanly as plain static files with instant browsing, interactive inspection of BOM/cut lists, and one-click access to downloads and the 3D tutorial.

## Accessibility & Inclusion

Follow modern web accessibility fundamentals (semantic HTML, keyboard navigation, visible focus states, WCAG AA contrast ≥4.5:1 for body text and ≥3:1 for large text, `prefers-reduced-motion` support, responsive touch targets on mobile/tablet).
