"""Piece 02: Desktop Linear-Shaft 3-Tier Turnover Crate & Mac mini M4 Thermal Rack (v1.1).

Zero-clash parametric 3D assembly built with build123d and genuine JLCFA OEM STEP profiles/nuts/connectors.
Coordinate system (facing front draw-out face, mm):
  X: left -> right   (0..250 frame, 250..275 right SKADIS pegboard, 275..335 headphone hook)
  Y: front -> rear   (0..20 front Ø8 shaft zone, 20..370 2020 post frame)
  Z: desk -> top     (0..25 M6 feet, 25..325 300mm 2020 posts, 395..400 floating 5mm top plate)
"""

from __future__ import annotations

from collections import Counter
from copy import deepcopy
from functools import lru_cache
from math import isclose
from pathlib import Path
import csv
import json
import sys

from build123d import (
    Align,
    Axis,
    Box,
    Color,
    Compound,
    Cone,
    Cylinder,
    Location,
    Plane,
    Polygon,
    RectangleRounded,
    SlotOverall,
    Vector,
    export_step,
    extrude,
    import_step,
)

from oem_loader import (
    oem_eddm_m4,
    oem_hidden_connector_2020,
    oem_nut_2020,
    oem_profile_section_2020,
)

ROOT = Path(__file__).resolve().parent.parent
OUT_STEP = ROOT / 'output' / 'step'
OUT_FAB = ROOT / 'output' / 'fabrication'
OUT_STEP.mkdir(parents=True, exist_ok=True)
OUT_FAB.mkdir(parents=True, exist_ok=True)

# ─────────────────────────── Master Dimensions (mm) ───────────────────────────
BASE_Z = 24.0                 # M6 adjustable leveling foot height (Z=0..24; flush with bottom SK8 Z=24..66!)
POST_LEN = 300.0              # 4x Euro 2020 posts (Z=24..324, top plastic cap 324..327)
FRAME_W = 250.0               # X: 0..250 (posts at 0..20 & 230..250, clear inner width 210)
INNER_W = 210.0
SK8_H = 32.8                  # Standard SK8 vertical split-clamp shaft support total height (Y=0..32.8)
SK8_CENTER_H = 20.0           # Standard SK8 shaft axis distance from mounting base (Y = 32.8 - 20.0 = 12.8)
SHAFT_ZONE_Y = SK8_H          # Y: 0..32.8 front SK8 linear shaft mounts (shaft axis at Y=12.8)
FRONT_POST_Y = SK8_H          # Y: 32.8..52.8
REAR_POST_Y = FRONT_POST_Y + 20.0 + 310.0  # Y: 362.8..382.8
SIDE_BEAM_LEN = 310.0         # Y: 52.8..362.8
FRAME_D = REAR_POST_Y + 20.0  # 382.8 mm overall depth including standard SK8 nose

# Vertical beam elevations (bottom of 2020 side & rear beams)
TIER_BEAM_Z = (35.0, 145.0, 255.0)    # Bottom=35..55, Middle=145..165, Top=255..275
PTFE_THICK = 0.5
RAIL_TOP_Z = tuple(z + 20.0 + PTFE_THICK for z in TIER_BEAM_Z)  # 55.5, 165.5, 275.5

# Crate & Top Thermal Box footprint (sleek low-profile 65mm outer height matching inner 60mm prototype!)
BOX_W, BOX_D, BOX_H = 200.0, 300.0, 65.0
BOX_X = 25.0                  # Centered in X=20..230 -> 5mm clearance per side
BOX_Y = FRONT_POST_Y + 25.0   # 57.8..357.8 (5mm clearance front & rear inside 310mm bay)

# Top floating plate accessory (exact KAKU 顶板附件 raised +50mm -> 400mm total)
PILLAR_Y = (FRONT_POST_Y + 68.0, FRONT_POST_Y + 282.0)  # Clears front/rear L-plates cleanly!
PILLAR_D = 12.0
PILLAR_H = 120.0              # Z=275..395
TOP_PLATE_Z = 395.0           # 5mm frosted acrylic top plate: Z=395..400
TOP_PLATE_T = 5.0

# Compact right-side SKADIS pegboard accessory (exact KAKU 侧板附件)
PEG_W, PEG_H, PEG_T = 230.0, 155.0, 5.0
PEG_Y0 = FRONT_POST_Y + 60.0  # Cleanly inset between front & rear 60mm L&T corner plates
PEG_Z0 = 132.5                # Z=132.5..287.5 (centered on middle Z=155 & upper Z=265 beams)
PEG_STANDOFF_L = 20.0         # X=250..270 (20mm gap behind board for SKADIS hook tabs)
PEG_X0 = FRAME_W + PEG_STANDOFF_L  # 270.0..275.0
PEG_MOUNT_Y = (PEG_Y0 + 16.0, PEG_Y0 + 214.0)   # Pitch 198mm, clears L&T plates by 10mm
PEG_MOUNT_Z = (155.0, 265.0)  # Pitch 110mm, aligned with middle & upper 2020 side beam T-slots

# Device reference dimensions (Mac mini M4 + Hagibis MC60 Pro)
DEV_X = (FRAME_W - 127.0) / 2.0  # 61.5..188.5 (31.5mm cooling clearance per side inside 190mm box)
DEV_Y = BOX_Y + 20.0             # 65.0 (20mm from box front -> ~135-145mm rear cable corridor inside box!)
MC60_D, MC60_H = 135.0, 30.0
MINI_D, MINI_H = 127.0, 50.0

# ─────────────────────────── Materials & Palette ───────────────────────────
PALETTE = {
    'aluminum': Color('#C4CDD4'),
    'chrome': Color('#E4EBF2'),
    'hardware': Color('#8B98A4'),
    'darksteel': Color('#42505C'),
    'plate': Color('#B4BFC9'),
    'cap': Color('#3E4750'),
    'rubber': Color('#3A4149'),
    'ptfe': Color('#F1F4F7'),
    'acrylic_frosted': Color(0.84, 0.90, 0.96, 0.62),
    'crate_blue': Color('#234B86'),
    'crate_yellow': Color('#D8A724'),
    'hook': Color('#E8ECEF'),
    'mac_silver': Color('#D4DCE3'),
    'mac_dark': Color('#252B33'),
    'dock_silver': Color('#9BA6B2'),
}

MIN = (Align.MIN,) * 3
parts: list[tuple[object, str]] = []
movers: dict[int, str] = {}
groups: dict[int, str] = {}
profile_rows: list[tuple] = []
joint_rows: list[tuple] = []


def box(x: float, y: float, z: float, w: float, d: float, h: float):
    return Box(w, d, h, align=MIN).moved(Location((x, y, z)))


def cyl(radius: float, length: float):
    return Cylinder(radius, length, align=(Align.CENTER, Align.CENTER, Align.MIN))


def along(shape, origin, direction):
    axis = Vector(direction).normalized()
    tangent = Vector(0, 1, 0) if abs(axis.X) > 0.9 else Vector(1, 0, 0)
    return shape.moved(Plane(origin, x_dir=tangent, z_dir=axis).location)


def bore(origin, direction, diameter: float, length: float):
    return along(cyl(diameter / 2.0, length), origin, direction)


def add_part(shape, name: str, material: str, group: str, moving: str | None = None):
    shape.label = name
    shape.color = PALETTE[material]
    parts.append((shape, material))
    groups[id(shape)] = group
    if moving:
        movers[id(shape)] = moving
    return shape


def make_subassembly(name: str, first_idx: int):
    c = Compound(children=[s for s, _ in parts[first_idx:]])
    c.label = name
    return c


# ─────────────────────────── Cached Reusable Geometry ───────────────────────────
@lru_cache
def section_2020():
    oem = oem_profile_section_2020()
    assert oem is not None, 'Missing genuine JLCFA OEM TXCJ-H6-2020-L50.step'
    return oem


@lru_cache
def profile_solid(length: float):
    return extrude(section_2020(), amount=round(length, 3))


@lru_cache
def screw_solid(d: float, length: float, style: str = 'button'):
    if style == 'flat' and int(round(d)) == 4 and int(round(length)) in (6, 8):
        oem = oem_eddm_m4(int(round(length)))
        if oem is not None:
            return oem
    if style == 'countersunk':
        hh = 2.6 if d >= 5 else 1.8
        head = Cone(d * 0.98, d / 2.0, hh, align=(Align.CENTER, Align.CENTER, Align.MIN))
        shank = cyl(d / 2.0, max(1.0, length - hh)).moved(Location((0, 0, hh)))
        return head + shank
    if style == 'button':
        hh = 2.2 if d >= 5 else 1.6
        head = Cylinder(d * 0.88, hh, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, -hh)))
        return head + cyl(d / 2.0, length)
    if style == 'socket':
        hh = d * 0.9
        head = Cylinder(d * 0.82, hh, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, -hh)))
        return head + cyl(d / 2.0, length)
    # set screw
    return cyl(d / 2.0, length)


@lru_cache
def nut_2020_solid(style: str = 'T'):
    oem = oem_nut_2020(style)
    assert oem is not None, f'Missing genuine JLCFA OEM 2020 nut ({style})'
    return oem


def add_slot_fastener(
    surface, inward, along_slot, d: float, length: float, stack: float,
    group: str, label: str, style: str = 'T', head: str = 'button',
    washer_od: float = 0.0, washer_t: float = 0.0, moving: str | None = None
):
    pt = Vector(surface)
    dir_in = Vector(inward).normalized()
    if washer_od > 0 and washer_t > 0:
        w = cyl(washer_od / 2.0, washer_t).cut(cyl((d + 0.5) / 2.0, washer_t + 0.4).moved(Location((0, 0, -0.2))))
        add_part(along(w, pt - dir_in * (stack + washer_t), dir_in),
                 f'{label} washer', 'hardware', group, moving)
    screw_start = pt - dir_in * (stack + washer_t)
    add_part(along(screw_solid(d, length, head), screw_start, dir_in),
             f'{label} M{int(d)}x{int(length)} screw', 'hardware', group, moving)
    nut_loc = Plane(pt, x_dir=Vector(along_slot).normalized(), z_dir=dir_in).location
    nut_sku = 'TPAA-N-6-M5' if style == 'T' else 'TPAB-N-6-M4'
    add_part(deepcopy(nut_2020_solid(style)).moved(nut_loc),
             f'{label} {nut_sku} OEM nut', 'darksteel', group, moving)


def add_profile(
    code: str, x: float, y: float, z: float, length: float, axis: str,
    purpose: str, group: str, tap_start: str = '直切', tap_end: str = '直切'
):
    starts = {'x': (x, y + 10.0, z + 10.0), 'y': (x + 10.0, y, z + 10.0), 'z': (x + 10.0, y + 10.0, z)}
    rots = {'x': (0, 90, 0), 'y': (-90, 0, 0), 'z': (0, 0, 0)}
    solid = deepcopy(profile_solid(length)).moved(Location(starts[axis], rots[axis]))
    add_part(solid, f'{code} | TXCJ-H6-2020 L={int(length)} ({purpose})', 'aluminum', group)
    profile_rows.append((
        code, group, purpose, 'TXCJ-H6-2020', round(length, 1), axis.upper(),
        round(x, 1), round(y, 1), round(z, 1), tap_start, tap_end, '无'
    ))


# ─────────────────────────── Flat L-Plate & T-Plate (TPDD-206) ───────────────────────────
@lru_cache
def flat_l_plate_solid():
    """2020 5-hole flat L-plate (60x60x4mm, 20mm arm width) in YZ plane, X in [0..4].
    Arms along +Y (0..60, Z=0..20) and +Z (0..60, Y=0..20). Holes at (10,10),(30,10),(50,10),(10,30),(10,50).
    """
    poly = Polygon((0, 0), (60, 0), (60, 20), (20, 20), (20, 60), (0, 60), align=None)
    plate = extrude(Plane.YZ * poly, amount=4.0)
    holes = [(10, 10), (30, 10), (50, 10), (10, 30), (10, 50)]
    for yy, zz in holes:
        plate = plate.cut(bore((-0.5, yy, zz), (1, 0, 0), 5.5, 5.0))
    return plate


@lru_cache
def flat_t_plate_solid():
    """2020 5-hole flat T-plate (60x60x4mm, 20mm arm width) in YZ plane, X in [0..4].
    Vertical arm Y in [0..20], Z in [-20..40]; horizontal arm Y in [0..60], Z in [0..20].
    """
    poly = Polygon((0, -20), (20, -20), (20, 0), (60, 0), (60, 20), (20, 20), (20, 40), (0, 40), align=None)
    plate = extrude(Plane.YZ * poly, amount=4.0)
    holes = [(10, -10), (10, 10), (10, 30), (30, 10), (50, 10)]
    for yy, zz in holes:
        plate = plate.cut(bore((-0.5, yy, zz), (1, 0, 0), 5.5, 5.0))
    return plate


# ─────────────────────────── Leveling Foot & End Cap ───────────────────────────
@lru_cache
def leveling_foot_m6():
    """Compact Ø24 M6 adjustable metal + rubber pad foot (DABU-D25-M6-L20): Z=0..24 seated under post."""
    pad = Cylinder(12.0, 5.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    cup = Cylinder(10.8, 3.5, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, 5.5)))
    hex_nut = Cylinder(5.5, 4.5, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, 19.5)))
    stud = Cylinder(3.0, 25.0, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, 9.0)))
    return pad, cup + stud + hex_nut


@lru_cache
def end_cap_2020():
    """Push-in 2020 plastic end cap (TPDP-G1-2020): 20x20x3mm flat lid + Ø4.8x6mm stem."""
    lid = Box(19.6, 19.6, 3.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    stem = Cylinder(2.3, 6.0, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, -6.0)))
    return lid + stem


# ─────────────────────────── Standard SK8 Split-Clamp Shaft Support ───────────────────────────
@lru_cache
def sk8_support_solid():
    """Standard SK8 vertical split-clamp aluminum Ø8 shaft support (W=42, B=32, T=14, h=20, H=32.8, G=6).
    Mounted vertically onto the front T-slot of a 2020 post (X centered at 10 -> X in [3..17],
    base flange at Y=26.8..32.8 flush with post front face Y=32.8, split nose at Y=0,
    Ø8 shaft axis along X at Y=12.8, Z=0; 2x Ø5.5 mounting holes at Z=±16mm).
    """
    # Base mounting flange: 14W(X) x 6D(Y: 26.8..32.8) x 42H(Z: -21..+21)
    flange = Box(14.0, 6.0, 42.0, align=(Align.CENTER, Align.MIN, Align.CENTER)).moved(Location((10.0, SK8_H - 6.0, 0.0)))
    # Stepped clamping tower: 14W(X) x 26.8D(Y: 0..26.8) x 18H(Z: -9..+9) + subtle shoulder taper
    tower = Box(14.0, SK8_H - 6.0, 18.0, align=(Align.CENTER, Align.MIN, Align.CENTER)).moved(Location((10.0, 0.0, 0.0)))
    shoulder = Box(14.0, 5.0, 23.0, align=(Align.CENTER, Align.MIN, Align.CENTER)).moved(Location((10.0, SK8_H - 11.0, 0.0)))
    blk = flange + tower + shoulder
    # Ø8.1 through-bore along X at Y = SK8_H - SK8_CENTER_H = 12.8, Z = 0
    shaft_y = SK8_H - SK8_CENTER_H  # 12.8
    blk = blk.cut(bore((2.0, shaft_y, 0.0), (1, 0, 0), 8.1, 16.0))
    # Authentic front horizontal clamping split slit (1.8mm tall along Z, Y = -0.5..shaft_y)
    blk = blk.cut(Box(16.0, shaft_y + 0.5, 1.8, align=(Align.CENTER, Align.MIN, Align.CENTER)).moved(Location((10.0, -0.5, 0.0))))
    # Vertical M4 clamping screw bore through the split front nose (Y = 4.6, Z = -9.5..+9.5)
    blk = blk.cut(bore((10.0, 4.6, -9.5), (0, 0, 1), 4.2, 19.0))
    # Two Ø5.5 mounting holes on top & bottom flange ears (Z = ±16.0 -> B = 32mm standard SK8 pitch!)
    for dz in (-16.0, 16.0):
        blk = blk.cut(bore((10.0, SK8_H - 6.5, dz), (0, 1, 0), 5.5, 7.5))
    return blk


# ─────────────────────────── Sleek Low-Profile Turnover Crate (300x200x65, NO handles) ───────────────────────────
@lru_cache
def eu2307_crate_solid():
    """Prototype-faithful sleek low-profile turnover crate: outer 200W x 300D x 65H (inner 160x258x60).
    NO handle cutouts — solid front/rear walls with authentic vertical buttress ribs, flared top lip,
    and subtle bottom base rim matching the real KAKU OF01 photo.
    Origin at (0,0,0) = MIN corner of outer bounding box (X: 0..200, Y: 0..300, Z: 0..65).
    """
    floor_t = 4.0
    # Lower stepped foot rim (192x292x4) + sleek main tub walls (188x288x61) + crisp flared top rim (200x300x10)
    base_step = Box(194.0, 294.0, 5.0, align=MIN).moved(Location((3.0, 3.0, 0.0)))
    body = Box(188.0, 288.0, 59.0, align=MIN).moved(Location((6.0, 6.0, 4.0)))
    top_rim = Box(200.0, 300.0, 9.0, align=MIN).moved(Location((0.0, 0.0, 56.0)))
    outer = base_step + body + top_rim
    # Authentic vertical reinforcing ribs on front/rear (4 ribs matching photo) & sides (4 ribs)
    for xx in (20.0, 74.0, 126.0, 180.0):
        outer += Box(5.0, 296.0, 56.0, align=MIN).moved(Location((xx - 2.5, 2.0, 2.0)))
    for yy in (32.0, 108.0, 192.0, 268.0):
        outer += Box(196.0, 5.0, 56.0, align=MIN).moved(Location((2.0, yy - 2.5, 2.0)))
    # Hollow clean interior cavity (176W x 276D x 61H -> ~60mm usable inner depth, ZERO handle holes!)
    cavity = Box(178.0, 278.0, 63.0, align=MIN).moved(Location((11.0, 11.0, floor_t)))
    return outer.cut(cavity)


# ─────────────────────────── Tier 1 Perforated 5mm Acrylic Thermal Box ───────────────────────────
def build_thermal_box(group: str, moving: str):
    """Custom 5mm frosted acrylic ventilated box: outer 200W x 300D x 75H (Z=275.5..350.5).
    - Bottom 5mm floor with 45 stadium vent slots (22x12mm) + 4x 8010 fan Ø3.4 holes (71.5x71.5 pitch)
    - Left & right 5mm walls with 5 horizontal cooling slots each
    - Front 150mm & rear 160mm FULL-HEIGHT 0mm-threshold open cable corridors (zero lip!)
    - 8x M3 anodized aluminum 10x10x10 cube corner blocks + M3x10 screws (100% glue-free!)
    """
    z0 = RAIL_TOP_Z[2]  # 275.5
    t = 5.0
    # 1. Perforated bottom floor (X=25..225, Y=45..345, Z=275.5..280.5)
    floor = Box(BOX_W, BOX_D, t, align=MIN)
    # 45 stadium slots: 5 cols x 9 rows
    slot_2d = SlotOverall(22.0, 12.0)
    slot_cut = extrude(slot_2d, amount=t + 2.0).moved(Location((0, 0, -1.0)))
    for row in range(9):
        yy = 34.0 + row * 25.0
        for col in range(5):
            xx = 39.0 + col * 30.0
            floor = floor.cut(slot_cut.moved(Location((xx, yy, 0.0))))
    # 4 optional 8010 USB fan holes centered under Mac mini / MC60 Pro at (100, 92) local
    for dx in (-35.75, 35.75):
        for dy in (-35.75, 35.75):
            floor = floor.cut(bore((100.0 + dx, 92.0 + dy, -1.0), (0, 0, 1), 3.4, t + 2.0))
    # 8 countersunk M3 floor holes for aluminum cube blocks
    cube_ys = (22.0, 150.0, 278.0)
    for xx in (10.0, BOX_W - 10.0):
        for yy in cube_ys:
            floor = floor.cut(bore((xx, yy, -0.5), (0, 0, 1), 3.4, t + 1.0))
    add_part(floor.moved(Location((BOX_X, BOX_Y, z0))),
             'T1-01 | 5mm 磨砂亚克力全镂空散热底板 (200x300, 45槽孔+8010扇位)', 'acrylic_frosted', group, moving)

    # 2. Left & right ventilated side walls (300D x 60H x 5T seated ON bottom floor Z=280.5..340.5 -> 65mm total height matching lower crates!)
    wall_h = BOX_H - t  # 60.0
    side_base = Box(t, BOX_D, wall_h, align=MIN)
    side_slot_2d = SlotOverall(38.0, 14.0)
    side_slot_cut = extrude(Plane.YZ * side_slot_2d, amount=t + 2.0).moved(Location((-1.0, 0, 0)))
    for yy in (48.0, 99.0, 150.0, 201.0, 252.0):
        side_base = side_base.cut(side_slot_cut.moved(Location((0.0, yy, 32.0))))
    for side_name, sx, block_x in (('左', BOX_X, BOX_X + t), ('右', BOX_X + BOX_W - t, BOX_X + BOX_W - t - 10.0)):
        add_part(deepcopy(side_base).moved(Location((sx, BOX_Y, z0 + t))),
                 f'T1-02 | 5mm 磨砂亚克力{side_name}通风侧板 (300x60)', 'acrylic_frosted', group, moving)
        # 3x 10x10x10mm M3 aluminum cube blocks per side (6 total on floor/wall joints)
        for idx, yy in enumerate(cube_ys, start=1):
            add_part(box(block_x, BOX_Y + yy - 5.0, z0 + t, 10.0, 10.0, 10.0),
                     f'T1-M3 | 10mm 铝合金 M3 连接方块 ({side_name}{idx})', 'hardware', group, moving)

    # 3. Front return cheeks (20mm wide each, Z=280.5..340.5 -> center 150mm 0-lip open!)
    for side_name, cx in (('前左', BOX_X + t), ('前右', BOX_X + BOX_W - t - 20.0)):
        add_part(box(cx, BOX_Y, z0 + t, 20.0, t, wall_h),
                 f'T1-03 | 5mm 磨砂亚克力{side_name}窄耳板 (20x60, 前留空150mm)', 'acrylic_frosted', group, moving)
    for side_name, bx in (('前左', BOX_X + t), ('前右', BOX_X + BOX_W - t - 10.0)):
        add_part(box(bx, BOX_Y + t, z0 + BOX_H - 18.0, 10.0, 10.0, 10.0),
                 f'T1-M3 | 10mm 铝合金 M3 上角方块 ({side_name})', 'hardware', group, moving)

    # 4. Rear return cheeks (15mm wide each, Z=280.5..340.5 -> center 160mm 0-lip open!)
    for side_name, cx in (('后左', BOX_X + t), ('后右', BOX_X + BOX_W - t - 15.0)):
        add_part(box(cx, BOX_Y + BOX_D - t, z0 + t, 15.0, t, wall_h),
                 f'T1-04 | 5mm 磨砂亚克力{side_name}窄耳板 (15x60, 后留空160mm)', 'acrylic_frosted', group, moving)
    for side_name, bx in (('后左', BOX_X + t), ('后右', BOX_X + BOX_W - t - 10.0)):
        add_part(box(bx, BOX_Y + BOX_D - t - 10.0, z0 + BOX_H - 18.0, 10.0, 10.0, 10.0),
                 f'T1-M3 | 10mm 铝合金 M3 上角方块 ({side_name})', 'hardware', group, moving)


# ─────────────────────────── Right SKADIS Pegboard & Headphone Hook ───────────────────────────
def build_pegboard_and_hook(group: str):
    """5mm frosted acrylic compact SKADIS pegboard (230x155, R12) + 4x Ø12x20 standoffs + headphone hook."""
    # Build in YZ plane (centered at local Y=115, Z=77.5) then extrude +X by 5mm
    board_2d = RectangleRounded(PEG_W, PEG_H, 12.0)
    board = extrude(Plane.YZ * board_2d, amount=PEG_T).moved(
        Location((PEG_X0, PEG_Y0 + PEG_W / 2.0, PEG_Z0 + PEG_H / 2.0))
    )
    # Staggered IKEA SKADIS slots: 5mm wide x 15mm tall, 40mm horizontal pitch, 24mm vertical pitch
    # 5 symmetric rows centered at local Z = 29.5, 53.5, 77.5, 101.5, 125.5 (exact 22mm top/bottom margins!)
    slot_2d = SlotOverall(15.0, 5.0)
    slot_cut = extrude(Plane(origin=(0, 0, 0), x_dir=(0, 0, 1), z_dir=(1, 0, 0)) * slot_2d, amount=PEG_T + 2.0)
    for r in range(5):
        zz = PEG_Z0 + 29.5 + r * 24.0
        y_off = 20.0 if r % 2 == 1 else 0.0
        cols = 4 if r % 2 == 1 else 5
        for c in range(cols):
            yy = PEG_Y0 + 35.0 + y_off + c * 40.0
            board = board.cut(slot_cut.moved(Location((PEG_X0 - 1.0, yy, zz))))
    # 4 mounting holes Ø5.5 at (Y=96/294, Z=155/265)
    for yy in PEG_MOUNT_Y:
        for zz in PEG_MOUNT_Z:
            board = board.cut(bore((PEG_X0 - 1.0, yy, zz), (1, 0, 0), 5.5, PEG_T + 2.0))
    add_part(board, 'PB-01 | 5mm 磨砂亚克力右侧宜家孔洞洞板 (230x155, R12)', 'acrylic_frosted', group)

    # 4x Ø12x20 anodized aluminum hollow standoffs + M5x30 button-head screws + Ø15 washers + OEM TPAA-N-6-M5
    st_body = cyl(6.0, PEG_STANDOFF_L).cut(cyl(2.75, PEG_STANDOFF_L + 0.4).moved(Location((0, 0, -0.2))))
    for idx, (yy, zz) in enumerate([(y, z) for y in PEG_MOUNT_Y for z in PEG_MOUNT_Z], start=1):
        add_part(along(deepcopy(st_body), (FRAME_W, yy, zz), (1, 0, 0)),
                 f'PB-S{idx} | Ø12x20 铝合金空心隔柱', 'aluminum', group)
        # Screw enters from X=275+1.2 inward (-X) through washer (1.2) + board (5) + standoff (20) = 26.2 -> L30 engages 3.8mm into T-nut (<6.1mm floor!)
        add_slot_fastener(
            surface=(FRAME_W, yy, zz), inward=(-1, 0, 0), along_slot=(0, 1, 0),
            d=5, length=30, stack=PEG_STANDOFF_L + PEG_T,
            group=group, label=f'PB-F{idx}', style='T', head='button',
            washer_od=15.0, washer_t=1.2
        )

    # SKADIS Headphone Hook mounted cleanly through exact top-center slot (r=4, c=2 -> Y=195.0, Z=258.0, 5x15mm)
    hy, hz = PEG_Y0 + 115.0, PEG_Z0 + 29.5 + 4 * 24.0  # Y=195.0, Z=258.0
    # Rear snap-in hook tab (sits in X=263.5..269.5 behind board -> 0.5mm air gap to board back!)
    rear_tab = box(PEG_X0 - 6.5, hy - 2.1, hz - 12.0, 6.0, 4.2, 14.0)
    # Narrow 4.2x6.0 pin passing through the 5.0x15.0 SKADIS slot (0.4mm clearance all around!)
    pin = box(PEG_X0 - 0.5, hy - 2.1, hz - 3.0, PEG_T + 0.6, 4.2, 6.0)
    # Front vertical backing plate & curved horizontal saddle arm protruding to X=335 (60mm arm!)
    back_plate = box(PEG_X0 + PEG_T + 0.1, hy - 14.0, hz - 22.0, 4.0, 28.0, 32.0)
    arm = box(PEG_X0 + PEG_T + 4.1, hy - 14.0, hz - 6.0, 52.0, 28.0, 5.0)
    tip = box(PEG_X0 + PEG_T + 52.1, hy - 14.0, hz - 6.0, 5.0, 28.0, 14.0)
    add_part(rear_tab + pin + back_plate + arm + tip,
             'PB-HK | 宜家孔洞洞板头戴式耳机挂钩 (外伸60mm)', 'hook', group)


# ─────────────────────────── Floating Top Plate Accessory (Z=395..400) ───────────────────────────
def build_top_plate_assembly(group: str):
    """5mm frosted acrylic top plate (250x350, R10) on 4x Ø12x120 brushed aluminum pillars
    bolted straight into the TOP T-slots of the upper horizontal 2020 side beams (exact KAKU 顶板附件!).
    """
    plate_2d = RectangleRounded(FRAME_W, FRAME_D - SHAFT_ZONE_Y, 10.0)
    plate = extrude(plate_2d, amount=TOP_PLATE_T).moved(
        Location((FRAME_W / 2.0, FRONT_POST_Y + (FRAME_D - SHAFT_ZONE_Y) / 2.0, TOP_PLATE_Z))
    )
    pillar_xs = (10.0, FRAME_W - 10.0)
    for xx in pillar_xs:
        for yy in PILLAR_Y:
            plate = plate.cut(bore((xx, yy, TOP_PLATE_Z - 1.0), (0, 0, 1), 5.5, TOP_PLATE_T + 2.0))
    add_part(plate, 'TP-01 | 5mm 磨砂亚克力加高悬空顶板 (250x350, R10)', 'acrylic_frosted', group)

    z_base = TIER_BEAM_Z[2] + 20.0  # 275.0 (top face of upper 2020 side beam)
    pillar_body = Cylinder(PILLAR_D / 2.0, PILLAR_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    flange = Cylinder(8.0, 3.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for idx, (xx, yy) in enumerate([(x, y) for x in pillar_xs for y in PILLAR_Y], start=1):
        add_part((deepcopy(pillar_body) + deepcopy(flange)).moved(Location((xx, yy, z_base))),
                 f'TP-P{idx} | Ø12x120 铝合金双M5内牙顶板支柱', 'aluminum', group)
        # Top countersunk M5x12 screw into pillar top
        add_part(along(screw_solid(5, 12, 'countersunk'), (xx, yy, TOP_PLATE_Z + TOP_PLATE_T), (0, 0, -1)),
                 f'TP-TS{idx} | M5x12 顶板沉头螺钉', 'hardware', group)
        # Bottom M5 stud + OEM TPAA-N-6-M5 T-nut in upper 2020 side beam top T-slot
        add_part(along(cyl(2.5, 14.0), (xx, yy, z_base + 9.0), (0, 0, -1)),
                 f'TP-BS{idx} | M5x14 双头机米螺柱', 'darksteel', group)
        nut_loc = Plane((xx, yy, z_base), x_dir=(0, 1, 0), z_dir=(0, 0, -1)).location
        add_part(deepcopy(nut_2020_solid('T')).moved(nut_loc),
                 f'TP-BN{idx} | TPAA-N-6-M5 OEM T-nut', 'darksteel', group)


# ─────────────────────────── Reference Devices (Mac mini M4 + Hagibis MC60 Pro) ───────────────────────────
def build_devices(group: str, moving: str):
    """Exact dimension reference solids for Hagibis MC60 Pro + Apple Mac mini M4 inside Tier 1."""
    z_floor = RAIL_TOP_Z[2] + 5.0  # 280.5 (top of 5mm perforated acrylic bottom)
    # 1. Hagibis MC60 Pro (127W x 135D x 30H, rounded corners R18)
    dock_2d = RectangleRounded(127.0, MC60_D, 18.0)
    dock = extrude(dock_2d, amount=MC60_H).moved(Location((DEV_X + 63.5, DEV_Y + MC60_D / 2.0, z_floor)))
    add_part(dock, 'DEV-01 | 海备思 MC60 Pro USB4 硬盘拓展坞 (127x135x30)', 'dock_silver', group, moving)
    # Front port faceplate accent on MC60 Pro (0.1mm proud of front face, zero intersection)
    add_part(box(DEV_X + 26.0, DEV_Y - 0.5, z_floor + 11.0, 75.0, 0.4, 8.0),
             'DEV-01P | MC60 Pro 前置接口区 (SD/USB/音频, 无遮挡)', 'mac_dark', group, moving)

    # 2. Apple Mac mini M4 (127W x 127D x 50H, recessed circular thermal foot at bottom 7mm)
    z_mini = z_floor + MC60_H  # 310.5
    foot = Cylinder(52.0, 7.0, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
        Location((DEV_X + 63.5, DEV_Y + MINI_D / 2.0, z_mini))
    )
    add_part(foot, 'DEV-02F | Mac mini M4 底部圆环进排风底座', 'mac_dark', group, moving)
    chassis_2d = RectangleRounded(127.0, MINI_D, 20.0)
    chassis = extrude(chassis_2d, amount=MINI_H - 7.0).moved(
        Location((DEV_X + 63.5, DEV_Y + MINI_D / 2.0, z_mini + 7.0))
    )
    add_part(chassis, 'DEV-02 | Apple Mac mini M4 主机 (127x127x50)', 'mac_silver', group, moving)
    # Front 2x USB-C + 3.5mm audio + LED indicators (0.1mm proud of front face)
    add_part(box(DEV_X + 28.0, DEV_Y - 0.5, z_mini + 20.0, 36.0, 0.4, 5.0),
             'DEV-02P | Mac mini M4 前置 2xUSB-C + 3.5mm 音频口', 'mac_dark', group, moving)


# ═══════════════════════════ ASSEMBLE FULL RACK ═══════════════════════════

# 1) 2020 Frame, Feet, Caps, L&T Plates, Rear Concealed TPDG-206-D5
idx_frame = len(parts)
post_coords = [
    ('P01', 0.0, FRONT_POST_Y, '左前立柱'),
    ('P02', 0.0, REAR_POST_Y, '左后立柱'),
    ('P03', FRAME_W - 20.0, FRONT_POST_Y, '右前立柱'),
    ('P04', FRAME_W - 20.0, REAR_POST_Y, '右后立柱'),
]
for code, px, py, desc in post_coords:
    add_profile(code, px, py, BASE_Z, POST_LEN, 'z', desc, 'frame', tap_start='M6x1 深15', tap_end='直切')
    pad, stud = leveling_foot_m6()
    add_part(deepcopy(pad).moved(Location((px + 10.0, py + 10.0, 0.0))),
             f'{code}-FT | DABU-D25-M6-L20 防滑胶垫', 'rubber', 'frame')
    add_part(deepcopy(stud).moved(Location((px + 10.0, py + 10.0, 0.0))),
             f'{code}-FS | DABU-D25-M6-L20 金属调节螺杆', 'hardware', 'frame')
    add_part(deepcopy(end_cap_2020()).moved(Location((px + 10.0, py + 10.0, BASE_Z + POST_LEN))),
             f'{code}-CAP | TPDP-G1-2020 2020顶端盖', 'cap', 'frame')

# 6 Side 2020 horizontal beams (L=310, Y=40..350)
s_idx = 1
for side_label, sx in (('左', 0.0), ('右', FRAME_W - 20.0)):
    for t_num, bz in enumerate(TIER_BEAM_Z, start=1):
        add_profile(f'S0{s_idx}', sx, FRONT_POST_Y + 20.0, bz, SIDE_BEAM_LEN, 'y',
                    f'{side_label}侧第{4-t_num}层承重梁', 'frame')
        s_idx += 1

# 3 Rear 2020 cross-beams (L=210, X=20..230, Y=350..370) + 6 genuine OEM TPDG-206-D5
oem_tpdg = oem_hidden_connector_2020()
assert oem_tpdg is not None, 'Missing genuine JLCFA OEM TPDG-206-D5.step'
for r_idx, bz in enumerate(TIER_BEAM_Z, start=1):
    add_profile(f'R0{r_idx}', 20.0, REAR_POST_Y, bz, INNER_W, 'x',
                f'背面第{4-r_idx}层横梁(盒底下方不挡线)', 'frame')
    for side_label, cx, x_dir in (('左', 20.0, (1, 0, 0)), ('右', 230.0, (-1, 0, 0))):
        # Seat OEM TPDG-206-D5 inside inner corner of post inner T-slot & rear cross-beam TOP T-slot
        # Centered at Y = REAR_POST_Y + 10.0 (360.0), zero protrusion past Y=370 and zero profile clash!
        u_vec = Vector(x_dir)
        v_vec = Vector(0, 0, 1)
        w_vec = u_vec.cross(v_vec)
        origin = Vector(cx, REAR_POST_Y + 10.0, bz + 20.0)
        loc = Plane(origin, x_dir=u_vec, z_dir=w_vec).location
        add_part(deepcopy(oem_tpdg).moved(loc),
                 f'J-R{r_idx}{side_label} | TPDG-206-D5 OEM 2020免打孔槽内角槽件', 'darksteel', 'frame')
        joint_rows.append((
            f'J-R{r_idx}{side_label}', 'rear', 'TPDG-206-D5', cx, REAR_POST_Y + 10.0, bz + 20.0,
            str(x_dir), '(0, 0, 1)', '背面横梁与后立柱槽内隐形连接(零凸出)', '自带2×M5顶丝'
        ))

# 8x L-Plates + 4x T-Plates on outer Left (X=-4..0) & outer Right (X=250..254)
l_plate_geo = flat_l_plate_solid()
t_plate_geo = flat_t_plate_solid()
for side_label, px_face, px_plate, inward_x in (('左', 0.0, -4.0, 1), ('右', FRAME_W, FRAME_W, -1)):
    # Front (Y=20..80, arm +Y) and Rear (Y=310..370, arm -Y)
    for end_label, is_front in (('前', True), ('后', False)):
        for t_idx, bz in enumerate(TIER_BEAM_Z):
            jname = f'PL-{side_label}{end_label}{t_idx+1}'
            if t_idx == 1:
                # Middle tier: 5-hole T-plate (vertical Z=125..185, horizontal Y arm 40mm into beam)
                if is_front:
                    p = deepcopy(t_plate_geo).moved(Location((px_plate, FRONT_POST_Y, bz)))
                    pts = [(FRONT_POST_Y + 10, bz - 10), (FRONT_POST_Y + 10, bz + 10), (FRONT_POST_Y + 10, bz + 30),
                           (FRONT_POST_Y + 30, bz + 10), (FRONT_POST_Y + 50, bz + 10)]
                else:
                    p = deepcopy(t_plate_geo).moved(
                        Plane((px_plate + 4.0, FRAME_D, bz), x_dir=(-1, 0, 0), z_dir=(0, 0, 1)).location
                    )
                    pts = [(FRAME_D - 10, bz - 10), (FRAME_D - 10, bz + 10), (FRAME_D - 10, bz + 30),
                           (FRAME_D - 30, bz + 10), (FRAME_D - 50, bz + 10)]
                sku = 'TPDD-S2-206-2020T'
            else:
                # Bottom (Z=35..95) & Top (Z=255..315): 5-hole L-plate
                if is_front:
                    p = deepcopy(l_plate_geo).moved(Location((px_plate, FRONT_POST_Y, bz)))
                    pts = [(FRONT_POST_Y + 10, bz + 10), (FRONT_POST_Y + 10, bz + 30), (FRONT_POST_Y + 10, bz + 50),
                           (FRONT_POST_Y + 30, bz + 10), (FRONT_POST_Y + 50, bz + 10)]
                else:
                    p = deepcopy(l_plate_geo).moved(
                        Plane((px_plate + 4.0, FRAME_D, bz), x_dir=(-1, 0, 0), z_dir=(0, 0, 1)).location
                    )
                    pts = [(FRAME_D - 10, bz + 10), (FRAME_D - 10, bz + 30), (FRAME_D - 10, bz + 50),
                           (FRAME_D - 30, bz + 10), (FRAME_D - 50, bz + 10)]
                sku = 'TPDD-S2-206-2020L'
            add_part(p, f'{jname} | {sku} 2020平板连接件', 'plate', 'frame')
            joint_rows.append((
                jname, 'side', sku, px_face, round(FRONT_POST_Y + 10.0 if is_front else FRAME_D - 10.0, 1), bz + 10.0,
                '(0, 0, 1)', '(0, 1, 0)' if is_front else '(0, -1, 0)',
                f'{side_label}{end_label}外侧平板连接', '5×M5×8半圆头螺钉 + TPAA-N-6-M5'
            ))
            # Fasteners: first 3 on vertical post (along Z), last 2 on horizontal beam (along Y)
            for k, (hy, hz) in enumerate(pts):
                along_dir = (0, 0, 1) if k < 3 else (0, 1, 0)
                add_slot_fastener(
                    surface=(px_face, hy, hz), inward=(inward_x, 0, 0), along_slot=along_dir,
                    d=5, length=8, stack=4.0, group='frame', label=f'{jname}-B{k+1}', style='T', head='button'
                )

sub_frame = make_subassembly('2020主框架、地脚、端盖、L&T连接板与隐形角槽件', idx_frame)

# 2) Front Linear Shaft Exoskeleton (3x Ø8x250 chrome shafts + 6x Standard SK8 split-clamp supports!)
idx_shafts = len(parts)
sk8_geo = sk8_support_solid()
shaft_y = SK8_H - SK8_CENTER_H  # 12.8 mm
for t_idx, bz in enumerate(TIER_BEAM_Z, start=1):
    cz = bz + 10.0
    # Ø8 x 250mm solid hard-chrome shaft along X (X=0..250, Y=12.8, Z=cz)
    shaft = along(cyl(4.0, FRAME_W), (0.0, shaft_y, cz), (1, 0, 0))
    add_part(shaft, f'SH-0{t_idx} | SFJ8-L250 Ø8x250镀硬铬实心光轴', 'chrome', 'shafts')
    for side_label, bx in (('左', 0.0), ('右', FRAME_W - 20.0)):
        add_part(deepcopy(sk8_geo).moved(Location((bx, 0.0, cz))),
                 f'SK8-{t_idx}{side_label} | SK8 标准立式开槽Ø8铝合金光轴支座 (42x14x32.8)', 'plate', 'shafts')
        # 2x M5x10 socket screws + OEM TPAA-N-6-M5 T-nuts locking top & bottom SK8 ears (Z=cz±16) into front 2020 vertical T-slot!
        for ear_idx, dz in enumerate((-16.0, 16.0), start=1):
            add_slot_fastener(
                surface=(bx + 10.0, FRONT_POST_Y, cz + dz), inward=(0, 1, 0), along_slot=(0, 0, 1),
                d=5, length=10, stack=6.0, group='shafts', label=f'SK8-{t_idx}{side_label}-B{ear_idx}',
                style='T', head='socket'
            )
        # Vertical M4x14 split-clamp tightening screw at the front nose (Y=4.6)
        add_part(along(screw_solid(4, 14, 'socket'), (bx + 10.0, 4.6, cz + 9.0), (0, 0, -1)),
                 f'SK8-{t_idx}{side_label}-CLAMP | M4x14 SK8开口夹紧螺钉', 'hardware', 'shafts')

sub_shafts = make_subassembly('前部3根Ø8镀铬实心光轴与6枚SK8标准开槽支座', idx_shafts)

# 3) 6x Aluminum L-Angle Drawer Guide Rails (20x20x2, L=306) + 0.5mm PTFE Glide Tape + OEM EDDM-M4-L6
idx_rails = len(parts)
rail_len = 306.0
rail_y0 = FRONT_POST_Y + 22.0
for t_idx, bz in enumerate(TIER_BEAM_Z, start=1):
    for side_label, is_left in (('左', True), ('右', False)):
        if is_left:
            vert = box(20.0, rail_y0, bz, 2.0, rail_len, 20.0)
            horiz = box(22.0, rail_y0, bz + 18.0, 18.0, rail_len, 2.0)
            ptfe = box(22.5, rail_y0 + 2.0, bz + 20.0, 17.0, rail_len - 4.0, PTFE_THICK)
            s_face, s_in = 20.0, -1
        else:
            vert = box(228.0, rail_y0, bz, 2.0, rail_len, 20.0)
            horiz = box(210.0, rail_y0, bz + 18.0, 18.0, rail_len, 2.0)
            ptfe = box(210.5, rail_y0 + 2.0, bz + 20.0, 17.0, rail_len - 4.0, PTFE_THICK)
            s_face, s_in = 230.0, 1
        add_part(vert + horiz, f'RL-{t_idx}{side_label} | 20x20x2 阳极氧化铝角条托轨 (L=306)', 'aluminum', 'rails')
        add_part(ptfe, f'PTFE-{t_idx}{side_label} | 0.5mm 铁氟龙顺滑胶带', 'ptfe', 'rails')
        for m_idx, yy in enumerate((rail_y0 + 53.0, rail_y0 + 153.0, rail_y0 + 253.0), start=1):
            add_slot_fastener(
                surface=(s_face, yy, bz + 10.0), inward=(s_in, 0, 0), along_slot=(0, 1, 0),
                d=4, length=6, stack=2.0, group='rails', label=f'RL-{t_idx}{side_label}-B{m_idx}',
                style='ball', head='flat'
            )

sub_rails = make_subassembly('三层20x20x2铝角条抽拉托轨与铁氟龙顺滑带', idx_rails)

# 4) Lower Two Prototype-Faithful Low-Profile Turnover Crates (300x200x65, NO handle cutouts!)
idx_crates = len(parts)
crate_geo = eu2307_crate_solid()
add_part(deepcopy(crate_geo).moved(Location((BOX_X, BOX_Y, RAIL_TOP_Z[0]))),
         'CR-03 | 第三层(底) 矮款无把手周转箱-深海蓝 (300x200x65)', 'crate_blue', 'crates', moving='tier3')
add_part(deepcopy(crate_geo).moved(Location((BOX_X, BOX_Y, RAIL_TOP_Z[1]))),
         'CR-02 | 第二层(中) 矮款无把手周转箱-工业黄 (300x200x65)', 'crate_yellow', 'crates', moving='tier2')
sub_crates = make_subassembly('下两层矮款无把手周转箱抽屉 (300x200x65)', idx_crates)

# 5) Top Tier 1 Custom 5mm Frosted Acrylic Perforated Thermal Box (0mm Front/Rear Threshold)
idx_tbox = len(parts)
build_thermal_box('thermal_box', moving='tier1')
sub_tbox = make_subassembly('第一层 5mm 磨砂亚克力前后留空镂空散热箱盒', idx_tbox)

# 6) Compact Right-Side SKADIS Pegboard Accessory + Headphone Hook
idx_peg = len(parts)
build_pegboard_and_hook('pegboard')
sub_peg = make_subassembly('右侧 230x155 宜家孔磨砂洞洞板与耳机挂钩', idx_peg)

# 7) Elevated Floating Top Plate Accessory (Z=395..400, 4x Ø12x120 Pillars)
idx_top = len(parts)
build_top_plate_assembly('top_plate')
sub_top = make_subassembly('加高 400mm 悬空磨砂亚克力顶板组件', idx_top)

# 8) Reference Device Envelope (Mac mini M4 + Hagibis MC60 Pro)
idx_dev = len(parts)
build_devices('devices', moving='tier1')
sub_dev = make_subassembly('设备占位校核 (Mac mini M4 + 海备思 MC60 Pro)', idx_dev)

# ═══════════════════════════ ASSERTIONS & ZERO-CLASH AUDIT ═══════════════════════════
assert len(profile_rows) == 13
cut_counter = Counter(int(r[4]) for r in profile_rows)
assert cut_counter == {300: 4, 310: 6, 210: 3}, cut_counter
assert isclose(sum(r[4] for r in profile_rows), 3690.0, abs_tol=1e-5)

model = Compound(children=[sub_frame, sub_shafts, sub_rails, sub_crates, sub_tbox, sub_peg, sub_top, sub_dev])
model.label = 'Piece 02 Desktop Linear-Shaft Mac mini Thermal Rack v1.1 | 250x370x400 mm (275W w/ pegboard) | JLCFA OEM 2020 + Ø8 Shaft + 5mm Frosted PMMA'

bb = model.bounding_box()
print(f'Assembled {len(parts)} parts across {len(model.children)} subassemblies.', flush=True)
print(f'Envelope (with hook): X=[{bb.min.X:.1f}, {bb.max.X:.1f}] ({bb.size.X:.1f}), '
      f'Y=[{bb.min.Y:.1f}, {bb.max.Y:.1f}] ({bb.size.Y:.1f}), '
      f'Z=[{bb.min.Z:.1f}, {bb.max.Z:.1f}] ({bb.size.Z:.1f}) mm', flush=True)

# Strict Solid-to-Solid Clash Audit (static + dynamic 220mm pull-out)
def _inter_vol(sa, sb) -> float:
    inter = sa.intersect(sb)
    if inter is None:
        return 0.0
    sols = inter.solids() if hasattr(inter, 'solids') else [inter]
    return sum(getattr(s, 'volume', 0.0) for s in sols)

for s, _ in parts:
    sb = s.bounding_box()
    if sb.max.Y > FRAME_D + 0.5 or sb.min.Y < -0.5:
        print(f'  [Y-EXTENT] {s.label}: Y=[{sb.min.Y:.2f}, {sb.max.Y:.2f}]', flush=True)

if '--check-clash' in sys.argv:
    def is_fastener(name: str) -> bool:
        nl = name.lower()
        return any(k in nl for k in ('screw', 'nut', '顶丝', '螺柱', '螺钉', 'cap', '端盖', 'washer', 'fs |'))

    # Filter structural solids for exact OpenCASCADE boolean clash check
    structural = [(i, s, s.bounding_box(), groups[id(s)], movers.get(id(s)))
                  for i, (s, _) in enumerate(parts) if not is_fastener(s.label)]
    clashes = []
    for a_idx in range(len(structural)):
        i, sa, ba, ga, ma = structural[a_idx]
        for b_idx in range(a_idx + 1, len(structural)):
            j, sb, bb2, gb, mb = structural[b_idx]
            # Fast AABB rejection with 0.05 mm tolerance
            if (ba.max.X <= bb2.min.X + 0.05 or bb2.max.X <= ba.min.X + 0.05 or
                ba.max.Y <= bb2.min.Y + 0.05 or bb2.max.Y <= ba.min.Y + 0.05 or
                ba.max.Z <= bb2.min.Z + 0.05 or bb2.max.Z <= ba.min.Z + 0.05):
                continue
            vol = _inter_vol(sa, sb)
            if vol > 0.15:
                clashes.append((vol, sa.label, sb.label))

    # Dynamic pull-out check: move tier1/tier2/tier3 forward by 60, 140, 220 mm (-Y) vs static parts
    dyn_clashes = []
    static_struct = [item for item in structural if item[4] is None]
    moving_struct = [item for item in structural if item[4] is not None]
    for pull in (60.0, 140.0, 220.0):
        shift = Location((0, -pull, 0))
        for _, sm, bm, _, mv in moving_struct:
            sm_m = sm.moved(shift)
            bm_m = sm_m.bounding_box()
            for _, ss, bs, _, _ in static_struct:
                if (bm_m.max.X <= bs.min.X + 0.05 or bs.max.X <= bm_m.min.X + 0.05 or
                    bm_m.max.Y <= bs.min.Y + 0.05 or bs.max.Y <= bm_m.min.Y + 0.05 or
                    bm_m.max.Z <= bs.min.Z + 0.05 or bs.max.Z <= bm_m.min.Z + 0.05):
                    continue
                vol = _inter_vol(sm_m, ss)
                if vol > 0.15:
                    dyn_clashes.append((pull, vol, sm.label, ss.label))

    print(f'CLASH AUDIT: static={len(clashes)}, dynamic(pull 60/140/220mm)={len(dyn_clashes)}', flush=True)
    for vol, a, b in clashes:
        print(f'  [STATIC CLASH] {vol:.3f} mm^3: {a}  <->  {b}', flush=True)
    for pull, vol, a, b in dyn_clashes:
        print(f'  [DYN CLASH @{pull}mm] {vol:.3f} mm^3: {a}  <->  {b}', flush=True)
    assert len(clashes) == 0 and len(dyn_clashes) == 0, 'Clash detected!'

# Export STEP (without reference devices in fabrication STEP? Keep full assembly STEP including toggleable devices subassembly!)
step_path = OUT_STEP / '桌面光轴主机架_整机装配.step'
assert export_step(model, step_path)
check = import_step(step_path)
assert len(check.children) == 8
assert all(s.is_valid for s in check.solids())
print(f'STEP exported & verified: {step_path.name} ({step_path.stat().st_size / 1e6:.2f} MB, {len(check.solids())} valid solids)', flush=True)

# Write fabrication CSVs
with (OUT_FAB / '型材切料与攻牙.csv').open('w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(('编号', '分组', '用途', '型材料号', '切长mm', '长度方向', '最小X', '最小Y', '最小Z', '起端', '末端', '侧面加工'))
    w.writerows(profile_rows)

with (OUT_FAB / '节点连接明细.csv').open('w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(('节点', '分组', '连接件', '交点X', '交点Y', '交点Z', '第一方向', '第二方向', '位置说明', '紧固件'))
    w.writerows(joint_rows)

# Export tessellated mesh JSON for 3D Tutorial HTML & Multi-angle Studio Renderer
if '--mesh' in sys.argv:
    mesh_data = []
    for shape, material in parts:
        verts, tris = shape.tessellate(0.22, 0.30)
        mesh_data.append({
            'name': shape.label,
            'material': material,
            'group': groups[id(shape)],
            'moving': movers.get(id(shape)),
            'vertices': [[round(v.X, 2), round(v.Y, 2), round(v.Z, 2)] for v in verts],
            'triangles': tris,
        })
    mesh_path = OUT_STEP / 'mac-mini-rack-mesh.json'
    mesh_path.write_text(json.dumps(mesh_data, separators=(',', ':')), encoding='utf-8')
    print(f'Tessellated {len(mesh_data)} components -> {mesh_path.name} ({mesh_path.stat().st_size / 1e6:.2f} MB)', flush=True)
