"""Load genuine JLCFA OEM STEP models shared from coffee-corner/cad/oem_jlcfa/."""

from functools import lru_cache
from pathlib import Path

from build123d import Align, Box, GeomType, Location, Plane, import_step

# Reuse genuine JLCFA OEM STEP library without duplicating binary STEP files
OEM_DIR = Path(__file__).resolve().parents[2] / 'coffee-corner' / 'cad' / 'oem_jlcfa'


def has_oem(filename: str) -> bool:
    return (OEM_DIR / filename).is_file()


@lru_cache
def _load_step(filename: str):
    return import_step(OEM_DIR / filename)


@lru_cache
def oem_profile_section_2020():
    """Exact JLCFA OEM TXCJ-H6-2020 2D cross-section centered at (0,0) in XY plane (+Z normal)."""
    filename = 'TXCJ-H6-2020-L50.step'
    if not has_oem(filename):
        return None
    solid = _load_step(filename)
    end_faces = [
        f for f in solid.faces()
        if f.geom_type == GeomType.PLANE and f.normal_at().X > 0.99
    ]
    end_face = max(end_faces, key=lambda f: f.area)
    cx = end_face.center().X
    loc = Plane(origin=(cx, -10.0, 10.0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)).location.inverse()
    return end_face.moved(loc)


@lru_cache
def oem_hidden_connector_2020():
    """OEM zero-drilling cast internal L-slot connector TPDG-206-D5.
    Inner corner near (0,0), arms along +X and +Y, thickness centered on Z=0.
    """
    if not has_oem('TPDG-206-D5.step'):
        return None
    s = _load_step('TPDG-206-D5.step')
    return s.moved(Location((-5.5, -5.5, 0)))


@lru_cache
def oem_nut_2020(style: str = 'T'):
    """OEM 2020 slot nut: X=along_slot, Y=across_slot, Z=inward (0=profile face)."""
    if style == 'T' and has_oem('TPAA-N-6-M5.step'):
        s = _load_step('TPAA-N-6-M5.step')
        return s.moved(Plane(origin=(0, 5.3, 0), x_dir=(0, 0, 1), z_dir=(0, -1, 0)).location.inverse())
    if style == 'ball' and has_oem('TPAB-N-6-M4.step'):
        s = _load_step('TPAB-N-6-M4.step')
        seated = s.moved(Plane(origin=(0, 1.40, 9.13), x_dir=(0, 0, 1), z_dir=(0, -1, 0)).location.inverse())
        clipped = seated.intersect(Box(20, 12, 6.08, align=(Align.CENTER, Align.CENTER, Align.MIN)))
        return clipped.solids()[0]
    return None


@lru_cache
def oem_eddm_m4(length: int = 6):
    """OEM EDDM-M4-L6/L8 ultra-low head screw (Z=0 head underside, +Z shank)."""
    fn = f'EDDM-M4-L{length}.step'
    if not has_oem(fn):
        return None
    s = _load_step(fn)
    return s.moved(Plane(origin=(-float(length), 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)).location.inverse())
