"""Generate audited 1:1 millimeter laser-cutting DXF files for Piece 02 (5mm Frosted Acrylic)."""

from __future__ import annotations

from math import cos, pi, sin
from pathlib import Path
import ezdxf
from ezdxf.units import MM

ROOT = Path(__file__).resolve().parent.parent
OUT_DXF = ROOT / 'output' / 'dxf'
OUT_DXF.mkdir(parents=True, exist_ok=True)


def new_doc(layers: list[str]):
    doc = ezdxf.new('R2010', units=MM)
    doc.header['$MEASUREMENT'] = 1
    for lyr in layers:
        doc.layers.new(lyr)
    return doc


def rounded_rect_pts(x0: float, y0: float, w: float, h: float, r: float, segs: int = 12) -> list[tuple[float, float]]:
    if r <= 0:
        return [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)]
    pts: list[tuple[float, float]] = []
    corners = [
        (x0 + w - r, y0 + r, -pi / 2, 0.0),
        (x0 + w - r, y0 + h - r, 0.0, pi / 2),
        (x0 + r, y0 + h - r, pi / 2, pi),
        (x0 + r, y0 + r, pi, 3 * pi / 2),
    ]
    for cx, cy, a0, a1 in corners:
        for i in range(segs + 1):
            a = a0 + (a1 - a0) * i / segs
            pts.append((round(cx + r * cos(a), 4), round(cy + r * sin(a), 4)))
    return pts


def stadium_slot_pts(cx: float, cy: float, length: float, width: float, vertical: bool = False, segs: int = 12):
    r = width / 2.0
    half_flat = max(0.0, (length - width) / 2.0)
    pts: list[tuple[float, float]] = []
    if not vertical:
        # Horizontal slot along X
        for i in range(segs + 1):
            a = -pi / 2 + pi * i / segs
            pts.append((round(cx + half_flat + r * cos(a), 4), round(cy + r * sin(a), 4)))
        for i in range(segs + 1):
            a = pi / 2 + pi * i / segs
            pts.append((round(cx - half_flat + r * cos(a), 4), round(cy + r * sin(a), 4)))
    else:
        # Vertical slot along Y
        for i in range(segs + 1):
            a = 0.0 + pi * i / segs
            pts.append((round(cx + r * cos(a), 4), round(cy + half_flat + r * sin(a), 4)))
        for i in range(segs + 1):
            a = pi + pi * i / segs
            pts.append((round(cx + r * cos(a), 4), round(cy - half_flat + r * sin(a), 4)))
    return pts


def add_poly(msp, pts, layer='CUT'):
    return msp.add_lwpolyline(pts, close=True, dxfattribs={'layer': layer})


def audit_and_save(doc, filename: str, expected_polys: int, expected_circles: int):
    path = OUT_DXF / filename
    doc.saveas(path)
    chk = ezdxf.readfile(path)
    assert chk.units == MM, 'DXF units must be MM'
    assert not chk.audit().errors, f'DXF audit errors: {chk.audit().errors}'
    msp = chk.modelspace()
    polys = list(msp.query('LWPOLYLINE'))
    circles = list(msp.query('CIRCLE'))
    assert len(polys) == expected_polys, f'{filename}: got {len(polys)} polys, expected {expected_polys}'
    assert all(p.closed for p in polys), f'{filename}: unclosed polyline'
    assert len(circles) == expected_circles, f'{filename}: got {len(circles)} circles, expected {expected_circles}'
    print(f'DXF OK: {filename} ({len(polys)} closed contours, {len(circles)} holes, {path.stat().st_size/1024:.1f} KB)')


def build_top_plate():
    """250W x 350D x 5mm Frosted Acrylic Floating Top Plate (R10 corners, 4x Ø5.5 pillar holes)."""
    doc = new_doc(['CUT', 'MOUNT_D5_5'])
    msp = doc.modelspace()
    add_poly(msp, rounded_rect_pts(0, 0, 250.0, 350.0, 10.0), 'CUT')
    # Matches assembly.py: plate X=0..250, Y=20..370; pillars at X=10/240, Y=88/302 -> local Y=68/282
    for x in (10.0, 240.0):
        for y in (68.0, 282.0):
            msp.add_circle((x, y), 5.5 / 2.0, dxfattribs={'layer': 'MOUNT_D5_5'})
    doc.set_modelspace_vport(400, center=(125, 175))
    audit_and_save(doc, '悬空顶板_250x350_5mm.dxf', expected_polys=1, expected_circles=4)


def build_right_pegboard():
    """230W x 155H x 5mm Frosted Acrylic Compact SKADIS Pegboard (R12 corners, 23 slots + 4x Ø5.5)."""
    doc = new_doc(['CUT', 'SKADIS_5x15', 'MOUNT_D5_5'])
    msp = doc.modelspace()
    add_poly(msp, rounded_rect_pts(0, 0, 230.0, 155.0, 12.0), 'CUT')
    slot_count = 0
    # Exact match to assembly.py: 5 symmetric rows at Y_local = 29.5, 53.5, 77.5, 101.5, 125.5
    for r in range(5):
        cy = 29.5 + r * 24.0
        x_off = 20.0 if r % 2 == 1 else 0.0
        cols = 4 if r % 2 == 1 else 5
        for c in range(cols):
            cx = 35.0 + x_off + c * 40.0
            add_poly(msp, stadium_slot_pts(cx, cy, 15.0, 5.0, vertical=True), 'SKADIS_5x15')
            slot_count += 1
    assert slot_count == 23
    # 4 mounting holes Ø5.5 matching assembly.py: Y_local = 16/214 (pitch 198), Z_local = 22.5/132.5 (pitch 110)
    for x in (16.0, 214.0):
        for y in (22.5, 132.5):
            msp.add_circle((x, y), 5.5 / 2.0, dxfattribs={'layer': 'MOUNT_D5_5'})
    doc.set_modelspace_vport(220, center=(115, 77.5))
    audit_and_save(doc, '右侧洞洞板_230x155_宜家孔_5mm.dxf', expected_polys=1 + 23, expected_circles=4)


def build_thermal_box_sheet():
    """All 7 panels of Tier 1 5mm Frosted Acrylic Thermal Box nested on one laser sheet (mm)."""
    doc = new_doc(['CUT', 'VENT_SLOT', 'FAN_8010_D3_4', 'MOUNT_M3_D3_4'])
    msp = doc.modelspace()
    polys = 0
    circles = 0

    # 1) Perforated Bottom Floor: 200 x 300 at origin (0, 0)
    add_poly(msp, rounded_rect_pts(0, 0, 200.0, 300.0, 2.0), 'CUT')
    polys += 1
    for row in range(9):
        cy = 34.0 + row * 25.0
        for col in range(5):
            cx = 39.0 + col * 30.0
            add_poly(msp, stadium_slot_pts(cx, cy, 22.0, 12.0, vertical=False), 'VENT_SLOT')
            polys += 1
    # 4x optional 8010 USB fan holes centered at (100, 92), pitch 71.5x71.5
    for dx in (-35.75, 35.75):
        for dy in (-35.75, 35.75):
            msp.add_circle((100.0 + dx, 92.0 + dy), 3.4 / 2.0, dxfattribs={'layer': 'FAN_8010_D3_4'})
            circles += 1
    # 6x M3 bottom cube block holes (left/right X=10/190, Y=22/150/278)
    for x in (10.0, 190.0):
        for y in (22.0, 150.0, 278.0):
            msp.add_circle((x, y), 3.4 / 2.0, dxfattribs={'layer': 'MOUNT_M3_D3_4'})
            circles += 1

    # 2 & 3) Left & Right Ventilated Side Walls: 300 x 60 each (matching 65mm sleek crate height!), placed at X=215, Y=0 & Y=72
    for idx, y0 in enumerate((0.0, 72.0)):
        x0 = 215.0
        add_poly(msp, rounded_rect_pts(x0, y0, 300.0, 60.0, 1.5), 'CUT')
        polys += 1
        for cx in (48.0, 99.0, 150.0, 201.0, 252.0):
            add_poly(msp, stadium_slot_pts(x0 + cx, y0 + 32.0, 38.0, 14.0, vertical=False), 'VENT_SLOT')
            polys += 1
        # 3 bottom M3 holes (Y=5 above floor) + 2 upper corner cheek M3 holes (Y=47 above floor)
        for mx in (22.0, 150.0, 278.0):
            msp.add_circle((x0 + mx, y0 + 5.0), 3.4 / 2.0, dxfattribs={'layer': 'MOUNT_M3_D3_4'})
            circles += 1
        for mx in (10.0, 290.0):
            msp.add_circle((x0 + mx, y0 + 47.0), 3.4 / 2.0, dxfattribs={'layer': 'MOUNT_M3_D3_4'})
            circles += 1

    # 4 & 5) Front Corner Return Cheeks: 20 x 60 x 2 (0-lip 150mm open front!), at X=215/247, Y=146
    for x0 in (215.0, 247.0):
        add_poly(msp, rounded_rect_pts(x0, 146.0, 20.0, 60.0, 1.0), 'CUT')
        polys += 1
        msp.add_circle((x0 + 5.0, 146.0 + 47.0), 3.4 / 2.0, dxfattribs={'layer': 'MOUNT_M3_D3_4'})
        circles += 1

    # 6 & 7) Rear Corner Return Cheeks: 15 x 60 x 2 (0-lip 160mm open rear!), at X=279/306, Y=146
    for x0 in (279.0, 306.0):
        add_poly(msp, rounded_rect_pts(x0, 146.0, 15.0, 60.0, 1.0), 'CUT')
        polys += 1
        msp.add_circle((x0 + 5.0, 146.0 + 47.0), 3.4 / 2.0, dxfattribs={'layer': 'MOUNT_M3_D3_4'})
        circles += 1

    doc.set_modelspace_vport(360, center=(260, 150))
    audit_and_save(doc, '第一层镂空散热盒_5mm亚克力展开件.dxf', expected_polys=polys, expected_circles=circles)


if __name__ == '__main__':
    build_top_plate()
    build_right_pegboard()
    build_thermal_box_sheet()
