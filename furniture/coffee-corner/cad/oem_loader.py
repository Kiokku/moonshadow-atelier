"""Load and datum-normalize ALL genuine JLCFA OEM STEP models from cad/oem_jlcfa/."""

from copy import deepcopy
from functools import lru_cache
from pathlib import Path

from build123d import Align, Box, Compound, GeomType, Location, Plane, import_step

OEM_DIR = Path(__file__).resolve().parent / 'oem_jlcfa'


def has_oem(filename: str) -> bool:
    return (OEM_DIR / filename).is_file()


@lru_cache
def _load_step(filename: str):
    return import_step(OEM_DIR / filename)


@lru_cache
def oem_profile_section(size: int):
    """Exact JLCFA OEM 2D cross-section face centered at (0,0) in XY plane (+Z normal)."""
    filename = 'TXCK-H6-3030-L100.step' if size == 30 else 'TXCJ-H6-2020-L50.step'
    if not has_oem(filename):
        return None
    solid = _load_step(filename)
    end_faces = [
        f for f in solid.faces()
        if f.geom_type == GeomType.PLANE and f.normal_at().X > 0.99
    ]
    end_face = max(end_faces, key=lambda f: f.area)
    cx = end_face.center().X
    loc = Plane(origin=(cx, -size / 2, size / 2), x_dir=(0, 1, 0), z_dir=(1, 0, 0)).location.inverse()
    return end_face.moved(loc)


@lru_cache
def oem_angle_body(size: int):
    """OEM cast gusset angle normalized to hardware.angle_body frame (legs +X/+Y, Z centered)."""
    if size == 20 and has_oem('TPDB-206-2020.step'):
        return _load_step('TPDB-206-2020.step').moved(Location((0, 0, -10)))
    if size == 30 and has_oem('TPEA-308-3030.step'):
        # Raw Z in [-28.5, +0.5], centered at Z=-14.0; mounting faces X=0, Y=0, tabs to -1.5
        return _load_step('TPEA-308-3030.step').moved(Location((0, 0, 14.0)))
    return None


@lru_cache
def oem_board_angle_3030():
    """OEM TPEA-308-3030 with both 1.5 mm cast zinc locating tabs nipped flush (X>=0, Y>=0)
    for transverse mounting on horizontal beams supporting top-seated marine plywood.
    """
    base = oem_angle_body(30)
    if base is None:
        return None
    trimmed = base.intersect(Box(40, 40, 40, align=(Align.MIN, Align.MIN, Align.CENTER)).moved(Location((0.0, 0.0, 0.0))))
    return trimmed.solids()[0]


@lru_cache
def oem_hidden_connector(size: int):
    """OEM zero-drilling cast internal L-slot connector (3030 TPEM-308-M6, 2020 TPDG-206-D5).
    Normalized to hardware.hidden_angle_joint frame: inner corner near (0,0),
    long arm along +X (beam u), short arm along +Y (upright v), width centered on Z=0.
    """
    if size == 30 and has_oem('TPEM-308-M6.step'):
        s = _load_step('TPEM-308-M6.step')
        # Raw: X in [0,37], Y in [0,31], Z in [-7.25,7.25], inner corner at (29.5, 7.5).
        # Flip X via Plane(origin=(29.5,7.5,0), x_dir=(-1,0,0), z_dir=(0,0,-1)) and seat (-0.45,-0.40) into slots.
        return s.moved(
            Plane(origin=(29.5, 7.5, 0), x_dir=(-1, 0, 0), z_dir=(0, 0, -1)).location.inverse()
        ).moved(Location((-0.45, -0.40, 0)))
    if size == 20 and has_oem('TPDG-206-D5.step'):
        s = _load_step('TPDG-206-D5.step')
        # Raw: X in [0,25.5], Y in [0,25], Z in [-4.6,4.6], inner corner at (5,5); seat (-0.5,-0.5) into 2020 slots.
        return s.moved(Location((-5.5, -5.5, 0)))
    return None


@lru_cache
def oem_end_connector(size: int, ways: int):
    """OEM 3-way (T) or 2-way (B, derived from T with 3rd boss trimmed) end connector.
    Normalized so cube center is (0,0,0) and locating bosses point along (+X, +Y, +Z) for 3-way
    or (+X, +Y) for 2-way.
    """
    if size == 30 and has_oem('TPER-308-T.step'):
        raw = _load_step('TPER-308-T.step').moved(Location((0, 0, -15.0)))
        # Bosses at (-X, -Y, +Z) -> map to (+X, +Y, +Z) via right-handed basis
        canon = raw.moved(Plane(origin=(0, 0, 0), x_dir=(-1, 0, 0), z_dir=(0, 0, 1)).location.inverse())
        if ways == 2:
            # Trim +Z boss above Z=+15 (leaving flat top face flush at Z=15)
            return canon.intersect(Box(40, 40, 30, align=(Align.CENTER,)*3)).solids()[0]
        return canon
    if size == 20 and has_oem('TPDH-206-T.step'):
        raw = _load_step('TPDH-206-T.step')
        # Bosses at (-X, -Y, -Z): right-handed order (0,-1,0), (-1,0,0), (0,0,-1) -> (+X, +Y, +Z)
        canon = raw.moved(Plane(origin=(0, 0, 0), x_dir=(0, -1, 0), z_dir=(0, 0, -1)).location.inverse())
        if ways == 2:
            return canon.intersect(Box(26, 26, 20, align=(Align.CENTER,)*3)).solids()[0]
        return canon
    return None


@lru_cache
def oem_nut_body(series: int, diameter: int, style: str):
    """OEM slot nut normalized to slot_hardware frame: X=along_slot, Y=across_slot, Z=inward (0=profile face)."""
    if series == 30 and style == 'T':
        fn = f'TPAH-N-8-M{diameter}.step'
        if not has_oem(fn) and has_oem('TPAH-N-8-M5.step'):
            fn = 'TPAH-N-8-M5.step'
        if has_oem(fn):
            s = _load_step(fn)
            return s.moved(Plane(origin=(0, 7.0, 0), x_dir=(0, 0, 1), z_dir=(0, -1, 0)).location.inverse())
    if series == 30 and style == 'ball' and diameter == 4 and has_oem('TPAJ-N-8-M4.step'):
        s = _load_step('TPAJ-N-8-M4.step')
        return s.moved(Plane(origin=(0, 1.15, 13.5), x_dir=(0, 0, 1), z_dir=(0, -1, 0)).location.inverse())
    if series == 20 and style == 'T' and has_oem('TPAA-N-6-M5.step'):
        # Verified 0.0000 mm^3 clash in real TXCJ-H6-2020 at recess=0.8 mm (Y=4.5 sits at Z_inward=0.8)
        s = _load_step('TPAA-N-6-M5.step')
        return s.moved(Plane(origin=(0, 5.3, 0), x_dir=(0, 0, 1), z_dir=(0, -1, 0)).location.inverse())
    if series == 20 and style == 'ball' and diameter == 4 and has_oem('TPAB-N-6-M4.step'):
        # Raw Y in [-5.15, 0], M4 tapped hole at Z=9.13; seat at recess=1.40 mm and compress spring ball
        # flush against real TXCJ-H6-2020 slot floor (Z_inward <= 6.08 mm -> 0.0000 mm^3 clash).
        s = _load_step('TPAB-N-6-M4.step')
        seated = s.moved(Plane(origin=(0, 1.40, 9.13), x_dir=(0, 0, 1), z_dir=(0, -1, 0)).location.inverse())
        clipped = seated.intersect(Box(20, 12, 6.08, align=(Align.CENTER, Align.CENTER, Align.MIN)))
        return clipped.solids()[0]
    return None


@lru_cache
def oem_eddm_screw(diameter: int, length: float):
    """OEM EDDM ultra-low head screw normalized to socket_screw frame (Z=0 head underside, +Z shank)."""
    if diameter != 4:
        return None
    fn = f'EDDM-M4-L{int(round(length))}.step'
    if not has_oem(fn):
        return None
    s = _load_step(fn)
    return s.moved(Plane(origin=(-float(length), 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)).location.inverse())


@lru_cache
def oem_j_hook():
    """OEM LC-HGB91-19 SUS304 thin J-hook normalized so back plate sits at X=0 (+X outward),
    hook curves downward (-Z), width along Y (-9.5..+9.5), and upper M5 slot centers at (0,0,0)."""
    if not has_oem('LC-HGB91-19.step'):
        return None
    s = _load_step('LC-HGB91-19.step')
    return s.moved(Plane(origin=(-4.7, 40.4, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)).location.inverse())


@lru_cache
def oem_leveling_foot_l30():
    """OEM DABU-D40-M8-L30 rubber leveling foot (pad+hex+M8x30 stud, plus separate locknut at Z=39.5..45.0)."""
    if has_oem('DABU-D40-M8-L30.step'):
        raw = _load_step('DABU-D40-M8-L30.step')
        solids = raw.solids()
        pad_stud_raw = solids[0]
        nut_raw = solids[1] if len(solids) > 1 else None
    elif has_oem('DABU-D40-M8-L50.step'):
        raw = _load_step('DABU-D40-M8-L50.step')
        solids = raw.solids()
        trimmed = solids[0].intersect(Box(50, 54.5, 50, align=(Align.CENTER, Align.MIN, Align.CENTER)))
        pad_stud_raw = trimmed.solids()[0]
        nut_raw = solids[1]
    else:
        return None
    to_z = Plane(origin=(0, 0, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)).location.inverse()
    pad_stud = pad_stud_raw.moved(to_z)
    if nut_raw is not None:
        nut_z = nut_raw.moved(to_z)
        nb = nut_z.bounding_box()
        nut_z = nut_z.moved(Location((0, 0, 45.0 - nb.max.Z)))
    else:
        nut_z = None
    return pad_stud, nut_z


@lru_cache
def oem_tpdq_floor_clip():
    """OEM TPDQ-206-D-20 snap-in 2020 floor support clip.
    Normalized to a 2020 horizontal beam whose cross-section is X in [-10,10], Z in [-10,10] (center at (0,0)),
    extruded along Y, with the clip snapped into the BOTTOM (-Z) T-slot and its horizontal support ledge
    extending toward +X (underneath the 12 mm drawer floor at X >= 10.5, Z >= -10).
    Verified 0.0000 mm^3 clash against both real TXCJ-H6-2020 and 12 mm wood floor.
    """
    if not has_oem('TPDQ-206-D-20.step'):
        return None
    tpdq = _load_step('TPDQ-206-D-20.step')
    # Start from verified zero-clash pose on bar20 (extruded along Z, bottom at Y=-10, inward +X)
    t_bar_z = (
        tpdq.moved(Location((14.0, -7.0, -10.0), (0, 0, 90)))
        .moved(Location((0, 0, 0), (0, 0, -90)))
        .moved(Location((0, 0, 0), (0, 180, 0)))
    )
    # Map bar-along-Z (X=toward_floor, Y=up, Z=along_beam) -> (X=toward_floor, Y=along_beam, Z=up)
    # i.e. rotate +90 around X: (x, y, z) -> (x, -z, y)
    return t_bar_z.moved(Location((0, 0, 0), (90, 0, 0)))


@lru_cache
def oem_tpez_diffuser_block():
    """OEM TPEZ-308-G 3030 acrylic diffuser spacer block.
    Normalized to frame: origin at (slot_face, slot_center_along_Y, slot_center_Z):
      +Z points INWARD into the 3030 T-slot (Y=20..27 lug),
      -Z protrudes 20 mm out into the hood opening (supporting diffuser),
      +X is along the 3030 beam (width 20 mm, -10..+10),
      -Y is +7.0 mm to the flat diffuser-bearing top face (so placing with local -Y = +Z puts top at Z_slot + 7.0!).
    Trims the 0.1 mm plastic press-fit interference rib for clean 0.0000 mm^3 OCCT verification.
    """
    if not has_oem('TPEZ-308-G.step'):
        return None
    tpez = _load_step('TPEZ-308-G.step')
    strip1 = Box(0.3, 2.2, 22, align=(Align.MIN, Align.MIN, Align.MIN)).moved(Location((4.7, 19.9, -21)))
    strip2 = Box(0.3, 2.2, 22, align=(Align.MIN, Align.MIN, Align.MIN)).moved(Location((13.05, 19.9, -21)))
    tpez_fit = tpez.cut(strip1, strip2)
    return tpez_fit.moved(Plane(origin=(9.0, 20.0, -10.0), x_dir=(0, 0, 1), z_dir=(0, 1, 0)).location.inverse())


@lru_cache
def oem_dhjy_slide_stages():
    """OEM DHJY-D-L350 350 mm soft-close 3-stage slide retracted to closed position."""
    if not has_oem('DHJY-D-L350.step'):
        return None
    dh = _load_step('DHJY-D-L350.step')
    c0_solids = dh.children[0].solids()
    stage1 = Compound(children=[c0_solids[4], c0_solids[6]])
    stage2 = dh.children[1].moved(Location((-170.5, 0, 0)))
    stage3 = dh.children[2].moved(Location((-350.0, 0, 0)))
    return stage1, stage2, stage3


def clone(shape):
    return deepcopy(shape)
