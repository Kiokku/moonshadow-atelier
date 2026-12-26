"""Nominal assembly geometry for the coffee-rack connections, in millimetres."""

from copy import deepcopy
from functools import lru_cache
import csv

from build123d import Align, Box, Cone, Cylinder, Location, Plane, Polygon, Sphere, Vector, extrude

from oem_loader import oem_angle_body, oem_eddm_screw, oem_end_connector, oem_hidden_connector, oem_nut_body

MIN = (Align.MIN,) * 3


def box(x, y, z, width, depth, height):
    return Box(width, depth, height, align=MIN).moved(Location((x, y, z)))


def cylinder(radius, length):
    return Cylinder(radius, length, align=(Align.CENTER, Align.CENTER, Align.MIN))


def along(shape, origin, direction):
    axis = Vector(direction)
    tangent = (0, 1, 0) if abs(axis.X) > 0.9 else (1, 0, 0)
    return shape.moved(Plane(origin, x_dir=tangent, z_dir=axis).location)


def bore(origin, direction, diameter, length):
    return along(cylinder(diameter / 2, length), origin, direction)


def catalog_angle(size):
    """Catalog mounting dimensions verified from OEM TPEA-308-3030.step (3.5 mm) & TPDB-206-2020.step (3.8 mm)."""
    if size == 30:
        return 'TPEA-308-3030-ZP', 35, 29, 3.5, 21, 8.0, 6
    return 'TPDB-206-2020', 28, 20, 3.8, 15, 6.5, 5


@lru_cache
def angle_body(size):
    oem = oem_angle_body(size)
    if oem is not None:
        return oem
    _, leg, width, thick, station, hole, _ = catalog_angle(size)
    body = box(0, 0, -width/2, leg, thick, width)
    body += box(0, thick, -width/2, thick, leg-thick, width)
    rib = Polygon((thick, thick), (leg-3, thick), (thick, leg-3), align=None)
    for z in (-width/2, width/2-2.2):
        body += extrude(rib, amount=2.2).moved(Location((0, 0, z)))
    travel = 7 if size==30 else 6
    ends = (station-travel/2,station+travel/2)
    flange = box(ends[0],-1,-hole/2,travel,thick+2,hole)
    upright = box(-1,ends[0],-hole/2,thick+2,travel,hole)
    tools = [flange,upright]
    for limit in ends:
        tools.extend((bore((limit,-1,0),(0,1,0),hole,thick+2),
                      bore((-1,limit,0),(1,0,0),hole,thick+2)))
    return body.cut(*tools)



@lru_cache
def socket_screw(diameter, length, head_style):
    if head_style == 'flat':
        oem = oem_eddm_screw(diameter, length)
        if oem is not None:
            return oem
    shank = cylinder(diameter/2, length)
    if head_style == 'countersunk':
        height = 2.4
        head = Cone(diameter*.96, diameter/2, height,
                    align=(Align.CENTER, Align.CENTER, Align.MIN))
        shank = cylinder(diameter/2, length-height).moved(Location((0,0,height)))
    else:
        height = 1.2 if head_style == 'flat' else (2 if head_style == 'low' else diameter)
        head = cylinder(diameter*.86, height).moved(Location((0,0,-height)))
    drive = Polygon((diameter*.31, 0), (diameter*.155, diameter*.27),
                    (-diameter*.155, diameter*.27), (-diameter*.31, 0),
                    (-diameter*.155,-diameter*.27), (diameter*.155,-diameter*.27), align=None)
    drive_z = 0 if head_style == 'countersunk' else -height
    return (shank + head).cut(extrude(drive, amount=min(1.4, height*.7)).moved(Location((0,0,drive_z))))


@lru_cache
def nut_body(series, diameter, style):
    oem = oem_nut_body(series, diameter, style)
    if oem is not None:
        return oem
    if series == 30:
        width, length, lip, thickness = (12.2, 16, 2.1, 4.4) if style == 'ball' else (11.6, 14, 2.1, 3.8)
        neck = 7.6
        body = box(-length/2,-width/2,lip,length,width,thickness)
        body += box(-length/2,-neck/2,.5,length,neck,lip-.5)
        if style == 'ball':
            body += Sphere(1.0).moved(Location((length/2 - 3.5, 0, lip+thickness-0.35)))
        return body.cut(bore((0,0,-.1),(0,0,1),diameter,8))
    # Euro 2020 (verified against OEM TXCJ-H6-2020.step: mouth 6.2 mm to depth 1.85 mm,
    # cavity 11.0 mm at 2.0..3.5 mm, 45-deg trapezoidal taper to width 6.1 mm at floor depth 6.1 mm)
    length = 13.0 if style == 'ball' else 10.0
    lip = 2.0
    neck = 5.6
    top_w = 9.0 if style == 'ball' else 9.6
    bot_z = 5.4 if style == 'ball' else 5.0
    bot_w = 6.2 if style == 'ball' else 7.2
    # Trapezoidal cross-section in Y-Z extruded along X (-length/2 .. +length/2)
    profile_yz = Polygon(
        (-neck/2, 0.5), (neck/2, 0.5),
        (neck/2, lip), (top_w/2, lip),
        (top_w/2, 3.4), (bot_w/2, bot_z),
        (-bot_w/2, bot_z), (-top_w/2, 3.4),
        (-top_w/2, lip), (-neck/2, lip),
        align=None,
    )
    body = extrude(Plane.YZ * profile_yz, amount=length).moved(Location((-length/2, 0, 0)))
    if style == 'ball':
        body += Sphere(0.6).moved(Location((length/2 - 2.5, 0, bot_z + 0.1)))
    return body.cut(bore((0,0,-.1),(0,0,1),diameter,7))


def slot_hardware(part, surface, inward, along_slot, series, diameter, length, stack,
                  moving=None, style='T', head='low', status=''):
    point, direction = Vector(surface), Vector(inward)
    origin = point - direction*stack
    part(along(socket_screw(diameter,length,head), origin, direction),
         f'{status}M{diameter} x {length:g} {head} socket screw', 'hardware', moving)
    orientation = Plane(point, x_dir=along_slot, z_dir=direction).location
    model = {('ball',30):'TPAJ-N-8',('ball',20):'TPAB-N-6',
             ('T',30):'TPAH-N-8',('T',20):'TPAA-N-6'}[style,series]
    part(deepcopy(nut_body(series,diameter,style)).moved(orientation),
         f'{status}{model}-M{diameter} {style} slot nut', 'hardware', moving)


def angle_joint(part, origin, u, v, size, joint, moving=None):
    """Origin is the intersection of the two mounting faces on their slot centrelines."""
    origin,u,v = Vector(origin),Vector(u),Vector(v)
    mapping = Plane(origin, x_dir=u, z_dir=u.cross(v)).location
    name, _, _, thick, station, _, diameter = catalog_angle(size)
    part(deepcopy(angle_body(size)).moved(mapping), f'{joint} | {name} slotted angle', 'hardware', moving)
    for point, into, along_slot in ((origin+u*station,-v,u),(origin+v*station,-u,v)):
        washers = 3.0 if size == 30 else 1.2
        length = 14 if size == 30 else 10
        washer = cylinder(diameter*.92,washers).cut(bore((0,0,-.1),(0,0,1),diameter+.4,washers+.2))
        part(along(washer,point-into*(thick+washers),into),
             f'M{diameter} angle washer set', 'steel', moving)
        slot_hardware(part, point, into, along_slot, size, diameter, length, thick+washers,
                      moving, head='socket')


def hidden_angle_joint(part, origin, u, v, size, joint, moving=None):
    """Zero-drilling cast internal L-slot connector (OEM 3030 TPEM-308-M6, OEM 2020 TPDG-206-D5)."""
    origin, u, v = Vector(origin), Vector(u), Vector(v)
    w = u.cross(v)
    model = 'TPEM-308-M6' if size == 30 else 'TPDG-206-D5'
    screw_d = 6 if size == 30 else 5
    mapping = Plane(origin, x_dir=u, z_dir=w).location
    oem = oem_hidden_connector(size)
    if oem is not None:
        part(deepcopy(oem).moved(mapping), f'{joint} | {model} OEM cast internal L-slot connector', 'darksteel', moving)
        # Set screws seated inside real OEM tapped holes
        stations = ((17.0, 13.1, 4.5), (13.5, 12.0, 3.5))[size == 20]
        for pt, into in ((origin + u * stations[0], -v), (origin + v * stations[1], -u)):
            part(along(cylinder(screw_d/2, stations[2]), pt + into * 1.0, into),
                 f'M{screw_d} set screw ({model})', 'steel', moving)
    else:
        if size == 30:
            arm_u, arm_v, slot_w, slot_d = 31.0, 24.6, 7.6, 5.5
        else:
            arm_u, arm_v, slot_w, slot_d = 24.6, 24.6, 5.6, 4.5
        leg_u = box(0.5, -slot_d, -slot_w/2, arm_u - 0.5, slot_d - 0.5, slot_w)
        leg_v = box(-slot_d, 0.5, -slot_w/2, slot_d - 0.5, arm_v - 0.5, slot_w)
        corner = box(-slot_d, -slot_d, -slot_w/2, slot_d + 0.5, slot_d + 0.5, slot_w)
        body = (leg_u + leg_v + corner).moved(mapping)
        part(body, f'{joint} | {model} cast internal L-slot connector', 'darksteel', moving)
        for pt, into in ((origin + u*(arm_u*0.65), -v), (origin + v*(arm_v*0.65), -u)):
            part(along(cylinder(screw_d/2, slot_d - 1.2), pt + into*0.8, into),
                 f'M{screw_d} set screw ({model})', 'steel', moving)


def drawer_corner(part, center, arms, moving=None, size=20):
    """Standard 20/30 series end block (OEM TPER-308-T/B or TPDH-206-T/B) with screws and caps."""
    center = Vector(center)
    arm_vecs = [Vector(a) for a in arms]
    half = size / 2
    screw_d, screw_l = (8, 16) if size == 30 else (6, 12)
    bore_d, pocket_d, pocket_depth = (8.8, 18.0, 24.5) if size == 30 else (6.8, 12.0, 17.0)
    seat_r1, seat_r2, seat_h, seat_off = (8.0, 4.4, 3.4, 23.0) if size == 30 else (6.0, 3.4, 2.55, 16.0)
    cap_d = 17.6 if size == 30 else 11.8
    prefix = 'TPER-308' if size == 30 else 'TPDH-206'
    name = f'{prefix}-T' if len(arm_vecs) == 3 else f'{prefix}-B'
    oem = oem_end_connector(size, len(arm_vecs))
    if oem is not None:
        if len(arm_vecs) == 3:
            e0, e1, e2 = arm_vecs
            if e0.cross(e1).dot(e2) < 0:
                e0, e1 = e1, e0
        else:
            e0, e1 = arm_vecs
            e2 = e0.cross(e1)
        loc = Plane(center, x_dir=e0, z_dir=e2).location
        part(deepcopy(oem).moved(loc), f'{name} OEM end connector', 'hardware', moving)
    else:
        blank = box(*(center-Vector(half,half,half)),size,size,size)
        tools = []
        for arm in arm_vecs:
            outer = center-arm*half
            tools.extend((bore(outer-arm,arm,bore_d,size+2), bore(outer-arm,arm,pocket_d,pocket_depth)))
            seat = Cone(seat_r1,seat_r2,seat_h,align=(Align.CENTER,Align.CENTER,Align.MIN))
            tools.append(along(seat,outer+arm*seat_off,arm))
        part(blank.cut(*tools), f'{name} end connector | dimensioned body', 'hardware', moving)
    for arm in arm_vecs:
        outer = center-arm*half
        part(along(socket_screw(screw_d,screw_l,'countersunk'),outer+arm*seat_off,arm),
             f'M{screw_d} x {screw_l} countersunk {prefix} screw', 'steel', moving)
        part(bore(outer,arm,cap_d,1.2), f'{prefix} flush access cap', 'aluminum', moving)


def write_csv(path, headers, rows):
    with path.open('w', encoding='utf-8-sig', newline='') as output:
        writer = csv.writer(output)
        writer.writerow(headers)
        writer.writerows(tuple(round(value, 3) if isinstance(value, float) else value
                               for value in row) for row in rows)
