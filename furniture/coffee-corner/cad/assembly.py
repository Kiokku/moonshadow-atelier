from collections import Counter
from copy import deepcopy
from functools import lru_cache
from math import atan2, degrees, hypot, isclose, sqrt
from pathlib import Path
import json
import sys

from hardware import angle_joint, along, bore, drawer_corner, hidden_angle_joint, slot_hardware, socket_screw, write_csv
from oem_loader import (
    oem_board_angle_3030,
    oem_dhjy_slide_stages,
    oem_j_hook,
    oem_leveling_foot_l30,
    oem_profile_section,
    oem_tpdq_floor_clip,
    oem_tpez_diffuser_block,
)

from build123d import Align, Box, Circle, Color, Compound, Cylinder, Edge, Location, Plane, Polygon, SlotCenterToCenter, Sphere, Wire, export_step, extrude, import_step, sweep

OUT = Path('output/step')
OUT.mkdir(parents=True, exist_ok=True)
BASE_Z = 45
COUNTER_TOP_Z, COUNTER_THICKNESS = 850, 18
COUNTER_Z = COUNTER_TOP_Z - COUNTER_THICKNESS
SHORT_POST_LENGTH = COUNTER_Z - BASE_Z
TALL_POST_LENGTH = 1390
PEGBOARD_BOTTOM_Z = 880
MIDDLE_SHELF_BEAM_Z = 430
MIDDLE_SHELF_THICKNESS = 12
EVA_THICKNESS = 1.0
BOTTOM_BEAM_Z = BASE_Z + 35  # 80 mm: gusset angles hang below (Z45..80) so beam top Z110 is 100% flat for 1 mm EVA + shelf
CABINET_WIDTH, CABINET_DEPTH = 960, 450
REAR_POST_Y = CABINET_DEPTH - 30
REAR_UPRIGHTS = (450, 930)
BAY_START, BAY_END = 480, 930
SIDE_CLEARANCE = 13.1
DRAWER_WIDTH = round(BAY_END - BAY_START - 2 * SIDE_CLEARANCE, 1)
DRAWER_HEIGHT, SIDE_FRAME_HEIGHT, DRAWER_DEPTH = 190, 120, 350
LOWER_DRAWER_FLOOR = 80
DRAWER_GAP = 30
MIDDLE_DRAWER_FLOOR = LOWER_DRAWER_FLOOR + DRAWER_HEIGHT + DRAWER_GAP
BASKET_HEIGHT_SHIFT = COUNTER_TOP_Z - 925
SLIDE_CENTER_Z = dict(lower=LOWER_DRAWER_FLOOR+10, middle=MIDDLE_DRAWER_FLOOR+10, basket=665+BASKET_HEIGHT_SHIFT)
FRONT_Y = 40
DRAWER_X = BAY_START + SIDE_CLEARANCE
ALUMINUM = 'aluminum'
HARDWARE = 'hardware'
PLYWOOD = 'wood'
ACRYLIC = 'acrylic'
FELT = 'felt'
FELT_THICKNESS = 9
LAMP_DIFFUSER = 'lamp_diffuser'
LAMP_LENS = 'lamp_lens'
PALETTE = {
    ALUMINUM: Color('#B6C0C3'), HARDWARE: Color('#789094'),
    PLYWOOD: Color('#BA9066'), ACRYLIC: Color(0.65, 0.87, 0.89, 0.6),
    'steel': Color('#A0AFB0'), 'rubber': Color('#465354'),
    'rail': Color('#52656D'), 'darksteel': Color('#40585E'),
    FELT: Color('#53595D'),
    LAMP_DIFFUSER: Color('#E9E8DF'), LAMP_LENS: Color('#FFE3AC'),
}
parts = []
profile_rows = []
joint_rows = []
pegboard_mounts = []
cut_lengths = []
movers = {}

def box(x, y, z, width, depth, height):
    return Box(width, depth, height, align=(Align.MIN,)*3).moved(Location((x, y, z)))

def cylinder(x, y, z, radius, length, axis='z'):
    rotations = {'z': (0, 0, 0), 'x': (0, 90, 0), 'y': (-90, 0, 0)}
    body = Cylinder(radius, length, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return body.moved(Location((x, y, z), rotations[axis]))

def part(shape, name, material, moving=None):
    shape.label = name
    shape.color = PALETTE[material]
    parts.append((shape, material))
    if moving:
        movers[id(shape)] = moving
    return shape

def assembly(name, first_index):
    result = Compound(children=[shape for shape, _ in parts[first_index:]])
    result.label = name
    return result

@lru_cache
def section(size):
    oem = oem_profile_section(size)
    if oem is not None:
        return oem
    half = size / 2
    mouth, recess, lip, depth, bore = {
        30: (4.1, 6.25, 2, 7.0, 3.4),
        20: (3.1, 5.15, 1.45, 6.05, 2.5),
    }[size]
    edge = (
        (-half, -half), (-mouth, -half), (-mouth, -half+lip),
        (-recess, -half+lip), (-recess, -half+depth), (recess, -half+depth),
        (recess, -half+lip), (mouth, -half+lip), (mouth, -half),
    )
    points = []
    for rotate in (lambda x,y:(x,y), lambda x,y:(-y,x), lambda x,y:(-x,-y), lambda x,y:(y,-x)):
        points.extend(rotate(x,y) for x,y in edge)
    return Polygon(*points, align=None) - Circle(bore)

@lru_cache
def profile_body(size, length):
    return extrude(section(size), amount=length)

def profile(x, y, z, size, length, axis, name, moving=None, taps=(), side_holes=()):
    half = size / 2
    starts = {'x': (x, y+half, z+half), 'y': (x+half, y, z+half), 'z': (x+half, y+half, z)}
    rotate = {'x': (0, 90, 0), 'y': (-90, 0, 0), 'z': (0, 0, 0)}
    base = profile_body(size, round(length, 3))
    diameter, depth = (8,20) if size == 30 else (6,15)
    for end in taps:
        # Nominal major diameter depicts the tapped length without modelling a helix.
        start_z = -.05 if end == 'start' else length-depth
        base = base.cut(cylinder(0,0,start_z,diameter/2,depth+.05))
    side_notes = []
    for hole_pos, hole_dir, hole_d, cbore_d, cbore_depth, note in side_holes:
        # Local coordinates of profile_body: extruded along local +Z from 0..length, section centered at (0,0)
        if hole_dir == 'y':
            base = base.cut(bore((0, -half - 0.5, hole_pos), (0, 1, 0), hole_d, size + 1.0))
            if cbore_d:
                base = base.cut(bore((0, -half - 0.5, hole_pos), (0, 1, 0), cbore_d, cbore_depth + 0.5))
        side_notes.append(note)
    group = moving or 'frame'
    index = 1 + sum(row[1] == group for row in profile_rows)
    prefix = {"frame": "F", "lower": "D1-", "middle": "D2-"}[group]
    item = f"{prefix}{index:02d}"
    tap = f'M{diameter}x{1.25 if size == 30 else 1:g} 深{depth}'
    profile_rows.append((item,group,name,f'TXCK-H6-3030' if size==30 else 'TXCJ-H6-2020',
                         length,axis.upper(),x,y,z,tap if 'start' in taps else '直切',
                         tap if 'end' in taps else '直切','; '.join(side_notes) if side_notes else '无'))
    if size == 30:
        cut_lengths.append(length)
    detail = ' | ' + ' and '.join(taps) + f' M{diameter} depth {depth}' if taps else ''
    return part(deepcopy(base).moved(Location(starts[axis], rotate[axis])),
                f'{item} | {name} | L{length:g} mm{detail}', ALUMINUM, moving)


def join_angle(origin, u, v, joint, size=30, moving=None):
    if moving:
        index = 1 + sum(row[1] == moving for row in joint_rows)
        joint = f'{moving}-A{index:02d} {joint.removeprefix(moving+" ")}'
    angle_joint(part, origin, u, v, size, joint, moving)
    joint_rows.append((joint,moving or 'frame', 'TPEA-308-3030-ZP' if size == 30 else 'TPDB-206-2020',
                       *origin, str(tuple(u)), str(tuple(v)),
                       '各脚沿槽中心 21 mm' if size == 30 else '各脚沿槽中心 15 mm',
                       '2×M6×14 + 2×TPAH-N-8-M6' if size == 30 else '2×M5×10 + 2×TPAA-N-6-M5'))


def join_hidden(origin, u, v, joint, size=30, moving=None):
    if moving:
        index = 1 + sum(row[1] == moving for row in joint_rows)
        joint = f'{moving}-H{index:02d} {joint.removeprefix(moving+" ")}'
    hidden_angle_joint(part, origin, u, v, size, joint, moving)
    model = 'TPEM-308-M6' if size == 30 else 'TPDG-206-D5'
    joint_rows.append((joint, moving or 'frame', model,
                       *origin, str(tuple(u)), str(tuple(v)),
                       '槽内免打孔L型角槽件(31x25)' if size == 30 else '2020槽内免打孔L型角槽件(25x25)',
                       '2×M6 内置顶丝' if size == 30 else '2×M5 内置顶丝'))


def cabinet_beam(x, y, z, length, axis, name, face, hidden=False):
    member = profile(x,y,z,30,length,axis,name)
    item = member.label.split(' | ')[0]
    height = z + 30 if face > 0 else z
    if axis == 'x':
        endpoints = ((x,y+15,height),(x+length,y+15,height))
        directions = ((1,0,0),(-1,0,0))
    else:
        endpoints = ((x+15,y,height),(x+15,y+length,height))
        directions = ((0,1,0),(0,-1,0))
    for suffix, point, direction in zip(('A','B'),endpoints,directions):
        if hidden:
            join_hidden(point,direction,(0,0,face),f'{item}-{suffix}',30)
        else:
            join_angle(point,direction,(0,0,face),f'{item}-{suffix}',30)


start = len(parts)
for x in (0, *REAR_UPRIGHTS):
    for y in (0, REAR_POST_Y):
        is_tall = (y == REAR_POST_Y and x in REAR_UPRIGHTS)
        # Tall rear uprights end at Z=BASE_Z+TALL_POST_LENGTH (1435, L=1390) to meet the standard 3030 3-way end connectors (TPER-308-T) at Z=1435..1465.
        length = TALL_POST_LENGTH if is_tall else SHORT_POST_LENGTH
        taps = ('start', 'end') if is_tall else ('start',)
        profile(x, y, BASE_Z, 30, length, 'z', '3030 upright', taps=taps)
        oem_foot = oem_leveling_foot_l30()
        if oem_foot is not None:
            pad_stud, lock_nut = oem_foot
            part(deepcopy(pad_stud).moved(Location((x+15, y+15, 0))),
                 'DABU-D40-M8-L30 OEM rubber leveling foot & stud', 'rubber')
            if lock_nut is not None:
                part(deepcopy(lock_nut).moved(Location((x+15, y+15, 0))),
                     'DABU-D40-M8-L30 OEM M8 hex locknut', HARDWARE)
        else:
            part(cylinder(x+15,y+15,0,20,9) + cylinder(x+15,y+15,9,9,4),
                 'D40 rubber leveling foot', 'rubber')
            part(cylinder(x+15,y+15,13,4,50), 'M8 x 50 leveling foot stud', HARDWARE)
            lock = cylinder(x+15,y+15,39,6.5,6).cut(cylinder(x+15,y+15,38.9,4,6.2))
            part(lock,'M8 leveling foot locknut', HARDWARE)
for z, face in ((BOTTOM_BEAM_Z,-1),(COUNTER_Z-30,-1)):
    for y in (0, 420):
        cabinet_beam(30,y,z,420,'x','3030 left crossmember',face)
        # Right front bottom crossmember (F08) uses concealed internal L-connectors so lower drawer pulls out cleanly without hitting angles.
        use_hidden_x = (z == BOTTOM_BEAM_Z and y == 0)
        cabinet_beam(BAY_START,y,z,450,'x','3030 right crossmember',face,hidden=use_hidden_x)
    for x in (0,450,930):
        # Bottom middle & right longitudinal beams (F12/F13) use concealed internal L-connectors cleanly below Z=80.
        use_hidden_y = (z == BOTTOM_BEAM_Z and x in (450,930))
        cabinet_beam(x,30,z,390,'y','3030 longitudinal frame beam',face,hidden=use_hidden_y)
for y in (0,420):
    cabinet_beam(30,y,MIDDLE_SHELF_BEAM_Z,420,'x','3030 left shelf beam',-1)
cabinet_beam(0,30,MIDDLE_SHELF_BEAM_Z,390,'y','3030 left side reinforcement',-1)
for name,relative_z in SLIDE_CENTER_Z.items():
    for x in (450,930):
        cabinet_beam(x,30,BASE_Z+relative_z-15,390,'y',f'3030 {name} slide support',1 if name=='lower' else -1)
# F30 lower pegboard rear crossmember removed (direct upright-slot mounting makes it redundant); top rear crossmember is joined by standard 3030 3-way end connectors (TPER-308-T).
profile(BAY_START,420,BASE_Z+TALL_POST_LENGTH,30,450,'x','3030 top rear crossmember',taps=('start','end'))
post_clearance = 1
notch_front = REAR_POST_Y - post_clearance
middle_notch_left = REAR_UPRIGHTS[0] - post_clearance
middle_notch_right = REAR_UPRIGHTS[0] + 30 + post_clearance
right_notch_left = REAR_UPRIGHTS[1] - post_clearance
counter_outline = Polygon(
    (0, 0), (CABINET_WIDTH, 0),
    (CABINET_WIDTH, notch_front), (right_notch_left, notch_front),
    (right_notch_left, CABINET_DEPTH), (middle_notch_right, CABINET_DEPTH),
    (middle_notch_right, notch_front), (middle_notch_left, notch_front),
    (middle_notch_left, CABINET_DEPTH), (0, CABINET_DEPTH),
    align=None,
)
countertop = extrude(counter_outline, amount=COUNTER_THICKNESS).moved(Location((0, 0, COUNTER_Z)))
part(countertop, 'Notched marine plywood countertop 960 x 450 x 18, top Z850', PLYWOOD)
# Left lower shelf (416 x 426 x 12, unified 12 mm E0 plywood with drawer floors) rests on 1 mm EVA strips on F07/F09 top (Z=110 -> EVA 110..111 -> board 111..123).
lower_beam_top = BOTTOM_BEAM_Z + 30
for eva_y in (13, 421):
    part(box(34, eva_y, lower_beam_top, 412, 16, EVA_THICKNESS),
         '1 mm EVA anti-slip cushion strip 412 x 16 x 1 (lower shelf)', 'rubber')
part(box(32, 12, lower_beam_top + EVA_THICKNESS, 416, 426, MIDDLE_SHELF_THICKNESS),
     'Left E0 plywood lower shelf 416 x 426 x 12 (on 1 mm EVA)', PLYWOOD)
def countertop_thin_l_clip(x, y, z, axis, toward_panel, name, screw_length=13):
    # Standard 20x22x2 mm thin stainless L-clip (no locating tabs): 2 mm thick, M5x8 into TPAH-N-8-M5 + ST4.8x13 wood screw.
    normal = (toward_panel,0,0) if axis=='x' else (0,toward_panel,0)
    flange_axis = (0,1,0) if axis=='x' else (1,0,0)
    origin = (x,y,z)
    plane = Plane(origin, x_dir=normal, z_dir=(0,0,-1)).location
    clip = box(0,-8,0,20,16,2) + box(0,-8,2,2,16,20)
    clip = clip.cut(bore((11,0,-1),(0,0,1),5.2,4), bore((-1,0,15),(1,0,0),5.5,4))
    part(clip.moved(plane), f'{name} | 20x20x2 thin stainless L-clip', HARDWARE)
    px, py = x + normal[0]*11, y + normal[1]*11
    part(along(socket_screw(4.8, screw_length, 'low'), (px, py, z - 2), (0, 0, 1)),
         f'ST4.8 x {screw_length} countertop wood screw | pilot after fitting', HARDWARE)
    slot_hardware(part, (x, y, z - 15), tuple(-u for u in normal), flange_axis, 30, 5, 8, 2.0)

shelf_beam_top = MIDDLE_SHELF_BEAM_Z + 30
for eva_y in (13, 421):
    part(box(34, eva_y, shelf_beam_top, 412, 16, EVA_THICKNESS),
         '1 mm EVA anti-slip cushion strip 412 x 16 x 1 (middle shelf)', 'rubber')
part(box(32, 12, shelf_beam_top + EVA_THICKNESS, 416, 426, MIDDLE_SHELF_THICKNESS),
     'Left E0 plywood middle shelf 416 x 426 x 12 (on 1 mm EVA)', PLYWOOD)
for x in (115,405,810):
    for y,toward in ((30,1),(420,-1)):
        countertop_thin_l_clip(x,y,COUNTER_Z,'y',toward,'Countertop')
felt_edge_gap = 3
felt_low_z = BASE_Z + felt_edge_gap
felt_height = SHORT_POST_LENGTH - 2*felt_edge_gap
felt_depth = 450 - 2*felt_edge_gap
felt_panel = box(-FELT_THICKNESS,felt_edge_gap,felt_low_z,FELT_THICKNESS,felt_depth,felt_height)
holes = []
for fixing_y in (15,435):
    for fixing_z in (BOTTOM_BEAM_Z+15,MIDDLE_SHELF_BEAM_Z+15,COUNTER_Z-34):
        holes.append(cylinder(-FELT_THICKNESS-1,fixing_y,fixing_z,2.75,FELT_THICKNESS+2,'x'))
        washer = cylinder(-FELT_THICKNESS-1.5,fixing_y,fixing_z,7,1.5,'x')
        washer = washer.cut(cylinder(-FELT_THICKNESS-1.6,fixing_y,fixing_z,2.75,1.7,'x'))
        part(washer,'PET felt D14 washer', 'darksteel')
        slot_hardware(part,(0,fixing_y,fixing_z),(1,0,0),(0,0,1),30,5,16,FELT_THICKNESS+1.5)
part(felt_panel.cut(*holes), 'Left charcoal PET felt cover 444 x 781 x 9', FELT)
hook_center_z = BASE_Z + SLIDE_CENTER_Z['basket']
oem_hook = oem_j_hook()
for y in (110,220,330):
    if oem_hook is not None:
        part(deepcopy(oem_hook).moved(Location((CABINET_WIDTH, y, hook_center_z))),
             'LC-HGB91-19-ZP2 OEM SUS304 thin J-hook', 'darksteel')
        slot_hardware(part,(CABINET_WIDTH,y,hook_center_z),(-1,0,0),(0,1,0),30,5,8,1.5)
    else:
        mount = box(CABINET_WIDTH,y-10,hook_center_z-15,3,20,30)
        mount = mount - cylinder(CABINET_WIDTH-1,y,hook_center_z,2.75,5,'x')
        part(mount,'Right hook external slot mounting plate', 'darksteel')
        slot_hardware(part,(CABINET_WIDTH,y,hook_center_z),(-1,0,0),(0,1,0),30,5,8,3)

        root_x, root_z = CABINET_WIDTH+3, hook_center_z-10
        left_x, arc_z = root_x+11, root_z-14
        right_x = left_x+24
        path = Wire([
            Edge.make_line((root_x,y,root_z),(root_x+4,y,root_z)),
            Edge.make_three_point_arc((root_x+4,y,root_z),
                (root_x+4+7/sqrt(2),y,root_z-7+7/sqrt(2)),(left_x,y,root_z-7)),
            Edge.make_line((left_x,y,root_z-7),(left_x,y,arc_z)),
            Edge.make_three_point_arc((left_x,y,arc_z),(left_x+12,y,arc_z-12),(right_x,y,arc_z)),
            Edge.make_line((right_x,y,arc_z),(right_x,y,arc_z+13)),
        ])
        section_plane = Plane(origin=(root_x,y,root_z), x_dir=(0,1,0), z_dir=(1,0,0))
        stem = sweep(section_plane * Circle(2.5),path)
        rounded_tip = Sphere(2.5).moved(Location((right_x,y,arc_z+13)))
        part(stem+rounded_tip, 'Right rail outward J hook', 'darksteel')
frame = assembly('Cabinet: 30 Euro 3030 profiles, gusset angles, leveling feet, felt and hooks', start)

start = len(parts)
peg_x, peg_y, peg_z = 450, 396, PEGBOARD_BOTTOM_Z
peg_w, peg_h, peg_t, peg_gap = 510, 274, 4, 2
pegboard_holes = [(55+j*25,24+i*25,3) for i in range(10) for j in range(17)]
for index in range(2):
    z = peg_z + index * (peg_h + peg_gap)
    board = box(peg_x, peg_y, z, peg_w, peg_t, peg_h)
    holes = [cylinder(peg_x+hx,peg_y-1,z+hz,radius,peg_t+2,'y')
             for hx,hz,radius in pegboard_holes]
    # Direct front-slot mounting on rear uprights F04 (X=465) and F06 (X=945): eliminates non-standard P02 and all rear nut clashes.
    for column_x in (465, 945):
        for mount_z in (z+17, z+peg_h-17):
            holes.append(cylinder(column_x, peg_y-1, mount_z, 2.75, peg_t+2, 'y'))
            gap = cylinder(column_x, 400, mount_z, 6, 20, 'y')
            gap = gap.cut(cylinder(column_x, 399.9, mount_z, 2.75, 20.2, 'y'))
            part(gap, 'D12 x 20 standard pegboard spacer | D5.5 through', HARDWARE)
            washer = cylinder(column_x, peg_y-1.5, mount_z, 7.5, 1.5, 'y')
            washer = washer.cut(cylinder(column_x, peg_y-1.6, mount_z, 2.75, 1.7, 'y'))
            part(washer, 'Pegboard D15 front washer (EPDA-S1W-K-5)', HARDWARE)
            # EDLG-S1-M5-L30 screw passes washer(1.0-1.5) + 4mm board + 20mm spacer = 25-25.5 mm and threads 4.5-5.0 mm into TPAH-N-8-M5 (clears 9.21 mm slot floor)
            slot_hardware(part, (column_x, 420, mount_z), (0, 1, 0), (0, 0, 1), 30, 5, 30, 25.5)
    board = board.cut(*holes)
    part(board, f'Clear pegboard {index+1} 510 x 274 x 4 | D6 P25 direct-mount', ACRYLIC)
assert peg_h*2 + peg_gap == 550
pegboards = assembly('Two 510 mm acrylic pegboards with direct upright-slot mounts', start)

oem_floor_clip = oem_tpdq_floor_clip()
def bottom_floor_supports(x, y, w, d, z, moving):
    if oem_floor_clip is not None:
        for sx, rot_z in ((x + 10, 0), (x + w - 10, 180)):
            for yy in (y + 70, y + d - 70):
                part(deepcopy(oem_floor_clip).moved(Location((sx, yy, z + 10), (0, 0, rot_z))),
                     'TPDQ-206-D-20 OEM 2020 snap-in floor support clip', 'steel', moving)
    else:
        for corner_x, direction_x in ((x,1),(x+w,-1)):
            for corner_y, direction_y in ((y,1),(y+d,-1)):
                first = (corner_x + 10*direction_x, corner_y + 63*direction_y)
                last = (corner_x + 63*direction_x, corner_y + 10*direction_y)
                dx, dy = last[0]-first[0], last[1]-first[1]
                prof = SlotCenterToCenter(hypot(dx,dy), 13, rotation=degrees(atan2(dy,dx)))
                plate = extrude(prof, amount=2).moved(Location((first[0]+dx/2,first[1]+dy/2,z-2)))
                holes = []
                for fraction in (0, 0.33, 0.67, 1):
                    px, py = first[0]+dx*fraction, first[1]+dy*fraction
                    holes.append(cylinder(px,py,z-3,2.25 if fraction in (0,1) else 1.8,4))
                    if fraction in (0,1):
                        slot_hardware(part,(px,py,z),(0,0,1),(0,1,0) if fraction==0 else (1,0,0),20,4,6,2,moving)
                    else:
                        part(along(socket_screw(3,10,'low'),(px,py,z-2),(0,0,1)),
                             'M3 x 10 wood screw | pilot after fitting',HARDWARE,moving)
                part(plate.cut(*holes),'Standard 2020 diagonal corner floor plate (4-hole)', 'steel', moving)

def acrylic_drawer(z, moving):
    start = len(parts)
    x, y, w, d, h = DRAWER_X, FRONT_Y, DRAWER_WIDTH, DRAWER_DEPTH, DRAWER_HEIGHT
    inner_w, inner_h = w-40, h-40
    back_top = z+SIDE_FRAME_HEIGHT-20
    both = ('start','end')
    for level in (z,z+h-20):
        profile(x+20,y,level,20,inner_w,'x','2020 front horizontal',moving,both)
    # Upper side beam center is at Z = back_top + 10 = z + 110; front upright starts at z + 20 -> local hole pos = 90 mm
    # Use JLCFA official Euro-2020 Z6 counterbore standard: d=6.5 through, d1=11.0, H=6.5 (clears 6.1 mm slot floor)
    upper_side_hole = ((back_top + 10 - (z + 20), 'y', 6.5, 11.0, 6.5, 'Z=90mm处 JLCFA标准Z6孔: Ø6.5通孔+前侧Ø11沉孔深6.5(锁上侧梁)'),)
    for sx, toward_center in ((x,1),(x+w-20,-1)):
        profile(sx,y,z+20,20,inner_h,'z','2020 front upright',moving,both,side_holes=upper_side_hole)
        drawer_corner(part,(sx+10,y+10,z+10),((toward_center,0,0),(0,0,1),(0,1,0)),moving,size=20)
        drawer_corner(part,(sx+10,y+10,z+h-10),((toward_center,0,0),(0,0,-1)),moving,size=20)
        # Concealed M6x25 socket screw seated at Z6 counterbore shoulder (H=6.5 mm -> 0.5 mm recessed) into tapped upper side beam
        part(along(socket_screw(6,25,'socket'),(sx+10,y+6.5,back_top+10),(0,1,0)),
             'M6 x 25 concealed upper-side lock screw', 'steel', moving)

    # Full-length 330 mm side beams (Y=60..390) flank inner rear cross rails (L=383.8), matching reference video & providing full slide-nut seating.
    for level in (z,back_top):
        profile(x+20,y+d-20,level,20,inner_w,'x','2020 inner rear horizontal',moving)
    for sx,toward_center in ((x,1),(x+w-20,-1)):
        profile(sx,y+d-20,z+20,20,SIDE_FRAME_HEIGHT-40,'z','2020 rear upright',moving)
        profile(sx,y+20,z,20,d-20,'y','2020 full-length lower side beam',moving,('start',))
        profile(sx,y+20,back_top,20,d-20,'y','2020 full-length upper side beam',moving,('start',))
        inner_x = sx+20 if toward_center==1 else sx
        rear_y = y+d-20
        # 4 rear-frame angles (X-Z plane)
        for level,face in ((z+20,1),(back_top,-1)):
            join_angle((inner_x,y+d-10,level),(toward_center,0,0),(0,0,face),
                       f'{moving} rear frame angle',20,moving)
        # 2 rear upper horizontal angles (X-Y plane)
        join_angle((inner_x,rear_y,back_top+10),(toward_center,0,0),(0,-1,0),
                   f'{moving} rear upper side angle',20,moving)
        # 2 concealed 2020 internal L-connectors locking lower side beam directly to rear horizontal (X-Y plane, zero wood interference; eliminates redundant Y-Z TPDB)
        join_hidden((inner_x,rear_y,z+10),(toward_center,0,0),(0,-1,0),
                    f'{moving} rear lower concealed L-connector',20,moving)
    # JLCFA standard Changhong acrylic (TPNT-T, rectangle cut only, no corner notches):
    # Width 383 mm sits cleanly between front uprights (inner_w 383.8 mm, 0.4 mm/side clearance -> never touches TPDH-206 blocks);
    # Height 160 mm seats 5 mm into top & bottom front rail slots (inner_h 150 mm + 2*5 mm).
    panel_w, panel_h = 383, inner_h + 10
    front_x = x + 20 + (inner_w - panel_w) / 2
    front_z = z + 15
    front_y = y + 7.5
    acrylic = box(front_x, front_y, front_z, panel_w, 5, panel_h)
    assert isclose(acrylic.volume, panel_w * panel_h * 5, abs_tol=1e-5)
    part(acrylic, f'JLCFA TPNT-T Changhong PMMA {panel_w:g} x {panel_h:g} x 5 | rect top-bottom inset, no corner cuts', ACRYLIC, moving)
    floor_z = z + 4.5 if oem_floor_clip is not None else z
    part(box(x+20.5,y+20.5,floor_z,inner_w-1,d-41,12),
         '12 mm plywood floor seated on 4 OEM TPDQ-206-D-20 clips inside base frame',PLYWOOD,moving)
    bottom_floor_supports(x, y, w, d, z, moving)
    return assembly(f'{moving.capitalize()} drawer: Euro 2020, full-length 330 mm sides, concealed front lock, plywood floor',start)

lower = acrylic_drawer(BASE_Z+LOWER_DRAWER_FLOOR, 'lower')
middle = acrylic_drawer(BASE_Z+MIDDLE_DRAWER_FLOOR, 'middle')

start = len(parts)
legacy = import_step('抽屉总装.step')
basket_parts = [p for p in legacy.children if p.label.startswith('Upper B')]
assert len(basket_parts) == 4, [p.label for p in legacy.children]
basket_front_floor = min(p.bounding_box().min.Z for p in basket_parts)
assert MIDDLE_DRAWER_FLOOR - (LOWER_DRAWER_FLOOR + DRAWER_HEIGHT) == 30
assert isclose(basket_front_floor + BASKET_HEIGHT_SHIFT - (MIDDLE_DRAWER_FLOOR + DRAWER_HEIGHT), 50, abs_tol=1e-5)
for p in basket_parts:
    material = 'rubber' if p.label.startswith('Upper B03') else 'steel'
    part(p.moved(Location((BAY_START, 0, BASE_Z+BASKET_HEIGHT_SHIFT))), p.label, material, 'basket')
basket = assembly('Upper SUS304 mesh cup basket with mounting plates and pad', start)

start = len(parts)
oem_slides = oem_dhjy_slide_stages()
for name,height in SLIDE_CENTER_Z.items():
    z = height+BASE_Z
    basket_rail = name=='basket'
    diameter = 4
    qualifier = 'JLCFA DHJY-D-L350 OEM (350 mm) | '
    for side, (outside, side_sign) in enumerate(((BAY_START,1),(BAY_END,-1)),start=1):
        slide_inner = outside+side_sign*SIDE_CLEARANCE
        # Verified directly against OEM DHJY-D-L350.step Z=0 open slots (clearing rear soft-close damper cartridge):
        # Outer rail M4 stations from front (Y=42): 35.0, 107.5, 171.5 -> Y = 77.0, 149.5, 213.5
        # Inner rail M4 stations from front (Y=42): 35.0, 131.0, 244.0 -> Y = 77.0, 173.0, 286.0
        # (Cup basket steel side plate holes from front edge Y=40: 37.0, 133.0, 246.0 mm)
        outer_y = (77.0, 149.5, 213.5)
        inner_stations = ((77.0, 0.0), (173.0, 0.0), (286.0, -0.2 * side_sign))
        if oem_slides is not None:
            slide_loc = Plane(
                origin=(outside + side_sign * (11.164 + 0.1), 42.0, z),
                x_dir=(0, -1, 0),
                z_dir=(0, 0, side_sign),
            ).location
            for stage, st_shape in enumerate(oem_slides, start=1):
                moving = None if stage == 1 else f'{name}_{stage}'
                part(deepcopy(st_shape).moved(slide_loc),
                     f'{qualifier}{name} side {side} stage {stage}', 'rail', moving)
        else:
            for stage,thick,offset,h in ((1,2.3,0,45),(2,4.2,3,37),(3,4.8,8.3,30)):
                sx = outside+offset if side_sign>0 else outside-offset-thick
                shape = box(sx,42,z-h/2,thick,350,h)
                if stage in (1,3):
                    stations = outer_y if stage==1 else tuple(yy for yy, _ in inner_stations)
                    shape = shape.cut(*(cylinder(sx-.2,yy,z,(diameter+.5)/2,thick+.4,'x') for yy in stations))
                moving = None if stage==1 else f'{name}_{stage}'
                part(shape, f'{qualifier}{name} side {side} stage {stage}', 'rail',moving)
        for yy in outer_y:
            # 0.10 mm stand-off + 1.52 mm OEM outer rail web + EDDM-M4-L8 (0.9 mm head) + OEM TPAJ-N-8-M4 ball nut
            slot_hardware(part,(outside,yy,z),(-side_sign,0,0),(0,1,0),
                          30,4,8,1.62,style='ball',head='flat',status=qualifier)
        if not basket_rail:
            for yy, dz in inner_stations:
                # 0.296 mm clearance + 1.55 mm OEM inner rail web + EDDM-M4-L6 (0.9 mm head) + TPAB-N-6-M4 ball nut
                slot_hardware(part,(slide_inner,yy,z+dz),(side_sign,0,0),(0,1,0),
                              20,4,6,1.85,f'{name}_3','ball',head='flat',status=qualifier)
        else:
            for yy, dz in inner_stations:
                screw_origin = (slide_inner-side_sign*1.85,yy,z+dz)
                part(along(socket_screw(4,12,'flat'),screw_origin,(side_sign,0,0)),
                     'M4 x 12 basket slide mounting screw',HARDWARE,'basket_3')
                center = slide_inner+side_sign*1.5
                inward = (side_sign,0,0)
                lock = bore((center,yy,z+dz),inward,8,4).cut(bore((center-side_sign*.1,yy,z+dz),inward,4,4.2))
                part(lock,'M4 basket steel side plate locknut',HARDWARE,'basket_3')
slides = assembly('Unified 350 mm JLCFA DHJY-D-L350 OEM slides on all three tiers',start)

start = len(parts)
hood_back_y = 420
hood_arm_len = 170
hood_front_y = hood_back_y - hood_arm_len - 30  # 220 (total 200 mm projection)
hood_z = BASE_Z + TALL_POST_LENGTH  # 1435
# 3030 standard 3-way (rear) and 2-way (front) end connectors replace non-standard P03/P04 and F31 angles.
for x in (450,930):
    profile(x,hood_front_y+30,hood_z,30,hood_arm_len,'y','Lamp hood cantilever arm',taps=('start','end'))
profile(480,hood_front_y,hood_z,30,450,'x','Lamp hood front crossmember',taps=('start','end'))
assert Counter(cut_lengths) == {1390: 2, 787: 4, 450: 6, 420: 6, 390: 13, 170: 2}
assert sum(cut_lengths) == 16558

for idx, (cx, inward_x) in enumerate(((465, 1), (945, -1)), start=1):
    # Rear 3030 3-way end connector (TPER-308-T): joins F04/F06 upright (-Z), F31 rear crossmember (±X), F32/F33 arm (-Y)
    drawer_corner(part, (cx, 435, hood_z+15), ((0, 0, -1), (inward_x, 0, 0), (0, -1, 0)), size=30)
    joint_rows.append((f'Hood-T{idx}', 'frame', 'TPER-308-T', cx, 435, hood_z+15,
                       '(0, 0, -1)', '(0, -1, 0)', '3030端面三通(立柱+后梁+灯臂)', '3×M8沉头螺钉 + 盖帽(选ZP)'))
    # Front 3030 2-way end connector (TPER-308-B): joins F32/F33 arm (+Y) and F34 front crossmember (±X)
    drawer_corner(part, (cx, 235, hood_z+15), ((0, 1, 0), (inward_x, 0, 0)), size=30)
    joint_rows.append((f'Hood-B{idx}', 'frame', 'TPER-308-B', cx, 235, hood_z+15,
                       '(0, 1, 0)', f'({inward_x}, 0, 0)', '3030端面两通(灯臂+前梁)', '2×M8沉头螺钉 + 盖帽(选ZP)'))

# Opal acrylic diffuser sits at Z=hood_z+22..25 (1517..1520), supported by 4 OEM TPEZ-308-G blocks (top flush at Z=hood_z+22.0).
part(box(482,252,hood_z+22,446,166,3),'Opal PMMA lamp cover 446 x 166 x 3',LAMP_DIFFUSER)
oem_tpez = oem_tpez_diffuser_block()
for y in (285,380):
    for leg_x, seat_x in ((480,480),(928.5,924)):
        slot_face = 480 if leg_x==480 else 930
        inward = (-1,0,0) if leg_x==480 else (1,0,0)
        if oem_tpez is not None:
            # Local +Z -> inward into 3030 slot, local -Y -> +Z (up 7.0 mm to exact hood_z+22.0!)
            x_dir = (0, 1, 0) if leg_x == 480 else (0, -1, 0)
            loc = Plane((slot_face, y + 6, hood_z + 15), x_dir=x_dir, z_dir=inward).location
            part(deepcopy(oem_tpez).moved(loc), 'TPEZ-308-G OEM 3030 acrylic diffuser support block', HARDWARE)
        else:
            leg = box(leg_x,y,hood_z+11,1.5,12,11)
            seat = box(seat_x,y,hood_z+20.5,6,12,1.5)
            screw_hole = cylinder(leg_x-1,y+6,hood_z+15,2,4,'x')
            part((leg+seat).cut(screw_hole),'TPEZ-308-G | FA standard 3030 acrylic diffuser support clip',HARDWARE)
            slot_hardware(part,(slot_face,y+6,hood_z+15),inward,(0,1,0),30,4,6,1.5)
# Perimeter LED channels inboard of 20 mm TPEZ-308-G blocks (X=503..516 & 894..907, >=3 mm X clearance):
for y in (253,406):
    part(box(518,y,hood_z+10,374,13,9),'374 mm aluminum light channel',ALUMINUM)
    part(box(518,y+1.5,hood_z+9,374,10,1),'Warm lens over LED strip',LAMP_LENS)
for x in (503,894):
    part(box(x,266,hood_z+10,13,140,9),'140 mm aluminum light channel',ALUMINUM)
    part(box(x+1.5,266,hood_z+9,10,140,1),'Warm lens over LED strip',LAMP_LENS)
hood = assembly('200 mm cantilever 3030 lamp hood with OEM TPER-308 end connectors, TPEZ-308-G blocks and LED channels',start)

model = Compound(children=[frame,pegboards,basket,middle,lower,slides,hood])
model.label = 'Coffee corner v2.2 FULL OEM | 850 mm countertop, 100% genuine JLCFA OEM STEP standard parts (TXCK/TXCJ/TPEA/TPEM/TPER/TPDB/TPDG/TPDH/TPDQ/TPEZ/DHJY/LC-HGB91/DABU/TPAH/TPAJ/TPAA/TPAB/EDDM) | mm'
step_file = OUT / '咖啡角置物架_整机装配.step'
assert export_step(model, step_file)
check = import_step(step_file)
dims = check.bounding_box().size
expected_w = 981.9 if oem_hook is not None else 1013.0
expected_h = BASE_Z + TALL_POST_LENGTH + 30  # 1465
assert all(isclose(actual,target,abs_tol=0.15) for actual,target in zip(dims,(expected_w,460,expected_h))), dims
assert len(check.children) == 7
assert len(check.solids()) == len(model.solids())
assert all(s.is_valid for s in check.solids())
print(f'STEP round-trip: {len(check.children)} subassemblies, {len(check.solids())} valid solids, {tuple(dims)} mm', flush=True)

fab = Path('output/fabrication')
fab.mkdir(parents=True, exist_ok=True)
write_csv(fab/'型材切料与攻牙.csv',
          ('编号','分组','用途','型材料号','切长mm','长度方向','最小X','最小Y','最小Z','起端','末端','侧面加工'),
          profile_rows)
write_csv(fab/'角码节点.csv',
          ('节点','分组','连接件','交点X','交点Y','交点Z','第一安装面槽方向','第二安装面槽方向','锁紧位置','紧固件'),
          joint_rows)

if '--mesh' in sys.argv:
    mesh_data=[]
    for shape, material in parts:
        vertices, triangles = shape.tessellate(0.28, 0.35)
        mesh_data.append(dict(name=shape.label, material=material, moving=movers.get(id(shape)),
                              vertices=[tuple(v) for v in vertices], triangles=triangles))
    (OUT/'coffee-full-mesh.json').write_text(json.dumps(mesh_data, separators=(',',':')))
    print(f'Tessellated {len(mesh_data)} preview components', flush=True)
