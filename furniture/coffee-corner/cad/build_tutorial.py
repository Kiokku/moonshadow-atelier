"""Generate a self-contained unified 3D Studio HTML combining two switchable primary modes:
  1) 3D Modular Assembly Tutorial (15 modular steps, 751/751 OEM parts, micro-part sequences)
  2) STEP 3D Model Viewer (9-item verification checklist, real-time clash check, drawer pull,
     exploded view, X/Y/Z live section clipping, dual-part gap measurement, layer & part inspector)

Both modes share ONE gzipped Int16 WebGL2 mesh payload (~3.2 MB, 100% offline, zero CDN deps).
"""

from __future__ import annotations

import base64
import gzip
import json
import math
import os
import struct
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
MESH_PATH = ROOT / "output" / "step" / "coffee-full-mesh.json"
OUT_WORKSPACE = ROOT / "output" / "咖啡角置物架_3D模块化安装教程.html"
OUT_ARTIFACT = (
    Path(os.environ["COFFEE_TUTORIAL_OUT"])
    if os.environ.get("COFFEE_TUTORIAL_OUT")
    else None
)


def compute_bbox(verts: list[list[float]]) -> list[float]:
    xs = [v[0] for v in verts]
    ys = [v[1] for v in verts]
    zs = [v[2] for v in verts]
    return [min(xs), min(ys), min(zs), max(xs), max(ys), max(zs)]


def center_of(bbox: list[float]) -> tuple[float, float, float]:
    return (
        (bbox[0] + bbox[3]) * 0.5,
        (bbox[1] + bbox[4]) * 0.5,
        (bbox[2] + bbox[5]) * 0.5,
    )


def norm3(v: tuple[float, float, float]) -> tuple[float, float, float]:
    m = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    if m < 1e-6:
        return (0.0, 0.0, 1.0)
    return (v[0] / m, v[1] / m, v[2] / m)


def scale3(v: tuple[float, float, float], s: float) -> list[float]:
    return [round(v[0] * s, 1), round(v[1] * s, 1), round(v[2] * s, 1)]


def sub3(a: tuple[float, float, float], b: tuple[float, float, float]) -> tuple[float, float, float]:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def add3(a: tuple[float, float, float], b: tuple[float, float, float]) -> tuple[float, float, float]:
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def classify_viewer_layer_and_tags(idx: int, raw: dict, bbox: list[float]) -> tuple[str, list[str]]:
    """Compute STEP 3D Viewer layer ID and audit highlight tags for each OEM part."""
    name = raw["name"]
    nl = name.lower()
    mat = raw["material"]
    mv = raw.get("moving") or ""
    cx, cy, cz = center_of(bbox)

    # Layer assignment matching original step_3d_viewer.html
    if idx >= 711 or (idx == 339):
        layer = "hood"
    elif 621 <= idx <= 710:
        layer = "rails"
    elif 617 <= idx <= 620:
        layer = "basket"
    elif 525 <= idx <= 616:
        layer = "middle_drawer"
    elif 433 <= idx <= 524:
        layer = "lower_drawer"
    elif 399 <= idx <= 432:
        layer = "pegboard"
    elif 371 <= idx <= 398:
        layer = "accessories"
    elif 340 <= idx <= 370:
        layer = "wood"
    else:
        layer = "frame"

    tags: list[str] = []
    if nl.startswith("f07 ") or nl.startswith("f09 ") or "f07-" in nl or "f09-" in nl:
        tags.append("f07_f09")
    if 33 <= idx <= 39:  # F08 + TPEM-308-M6
        tags.extend(["fix_f08", "concealed"])
    if 85 <= idx <= 98:  # F12/F13 + TPEM-308-M6
        tags.extend(["fix_f12_f13", "concealed"])
    if layer == "pegboard":
        tags.append("fix_pegboard")
    if layer == "hood" and ("tpez-308" in nl or "light channel" in nl or "warm lens" in nl):
        tags.append("fix_led_clip")
    if layer == "hood" and ("tper-308" in nl or nl.startswith("f30 ") or nl.startswith("f31 ") or nl.startswith("f32 ") or nl.startswith("f33 ")):
        tags.append("fix_hood_tpdh")
    if "tpdh-206" in nl:
        tags.append("tpdh_206")
    if "tpdg-206" in nl or "tpem-308" in nl:
        tags.append("concealed")
    if layer in ("lower_drawer", "middle_drawer") and (
        "side beam" in nl or "tpdg-206" in nl or "rear upper side angle" in nl
    ):
        tags.append("fix_drawer_side")
    if layer in ("lower_drawer", "middle_drawer") and (
        "concealed upper-side lock" in nl or "tpdq-206" in nl or "tpnt-t" in nl
    ):
        tags.append("fix_drawer_std")
    if layer == "rails" and "stage" in nl:
        tags.append("rail_stage")
    if layer == "wood" and ("l-clip" in nl or "eva" in nl or "wood screw" in nl):
        tags.append("fix_board_std")

    return layer, sorted(set(tags))


def normalize_viewer_move(mv: str | None) -> str | None:
    """Map build123d moving tags (lower/lower_2/lower_3 etc.) to viewer kinematic keys."""
    if not mv:
        return None
    if mv in ("lower", "lower_3"):
        return "lower"
    if mv == "lower_2":
        return "lower_mid"
    if mv in ("middle", "middle_3"):
        return "middle"
    if mv == "middle_2":
        return "middle_mid"
    if mv in ("basket", "basket_3"):
        return "basket"
    if mv == "basket_2":
        return "basket_mid"
    return mv


def build_part_assignments(raw_parts: list[dict]) -> tuple[list[dict], list[dict]]:
    """Assign every single one of the 751 parts to an exact modular step, sub-phase, and insertion vector."""
    n_parts = len(raw_parts)
    bboxes = [compute_bbox(p["vertices"]) for p in raw_parts]
    centers = [center_of(b) for b in bboxes]

    records: list[dict | None] = [None] * n_parts

    def assign(
        idx: int,
        step: str,
        phase: int,
        vec: list[float],
        role: str,
        module: str,
        clone_of: str | None = None,
    ) -> None:
        assert records[idx] is None, f"Duplicate assignment for part {idx}: {raw_parts[idx]['name']}"
        records[idx] = {
            "step": step,
            "phase": phase,
            "vec": [round(float(x), 1) for x in vec],
            "role": role,
            "module": module,
            "clone_of": clone_of,
        }

    def assign_tpea_or_tpdb(
        start_idx: int,
        step: str,
        base_phase: int,
        module: str,
        scale_factor: float = 1.0,
        clone_of: str | None = None,
    ) -> None:
        c_w1, c_n1 = centers[start_idx + 1], centers[start_idx + 3]
        c_w2, c_n2 = centers[start_idx + 4], centers[start_idx + 6]
        d1 = norm3(sub3(c_w1, c_n1))
        d2 = norm3(sub3(c_w2, c_n2))
        bis = norm3(add3(d1, d2))

        assign(start_idx + 3, step, base_phase + 0, scale3(d1, 24 * scale_factor), "nut", module, clone_of)
        assign(start_idx + 6, step, base_phase + 0, scale3(d2, 24 * scale_factor), "nut", module, clone_of)
        assign(start_idx + 0, step, base_phase + 1, scale3(bis, 42 * scale_factor), "angle", module, clone_of)
        assign(start_idx + 1, step, base_phase + 2, scale3(d1, 46 * scale_factor), "washer", module, clone_of)
        assign(start_idx + 4, step, base_phase + 2, scale3(d2, 46 * scale_factor), "washer", module, clone_of)
        assign(start_idx + 2, step, base_phase + 3, scale3(d1, 78 * scale_factor), "screw", module, clone_of)
        assign(start_idx + 5, step, base_phase + 3, scale3(d2, 78 * scale_factor), "screw", module, clone_of)

    def assign_hidden_l(
        start_idx: int,
        step: str,
        body_phase: int,
        screw_phase: int,
        module: str,
        body_vec: list[float],
        clone_of: str | None = None,
    ) -> None:
        c_body = centers[start_idx]
        assign(start_idx, step, body_phase, body_vec, "hidden", module, clone_of)
        for s_off in (1, 2):
            c_s = centers[start_idx + s_off]
            b_s = bboxes[start_idx + s_off]
            sz = (b_s[3] - b_s[0], b_s[4] - b_s[1], b_s[5] - b_s[2])
            min_ax = min(range(3), key=lambda k: sz[k])
            d = [0.0, 0.0, 0.0]
            diff = c_s[min_ax] - c_body[min_ax]
            if abs(diff) < 0.5:
                d[min_ax] = -1.0 if min_ax == 2 else 1.0
            else:
                d[min_ax] = 1.0 if diff > 0 else -1.0
            assign(
                start_idx + s_off,
                step,
                screw_phase,
                [round(d[0] * 32.0, 1), round(d[1] * 32.0, 1), round(d[2] * 32.0, 1)],
                "screw",
                module,
                clone_of,
            )

    def assign_end_connector(
        body_idx: int,
        n_arms: int,
        step_body: str,
        phase_body: int,
        body_vec: list[float],
        module: str,
        arm_overrides: dict[int, tuple[str, int, int]] | None = None,
        clone_of: str | None = None,
    ) -> None:
        assign(body_idx, step_body, phase_body, body_vec, "connector", module, clone_of)
        for a in range(n_arms):
            s_idx = body_idx + 1 + 2 * a
            c_idx = body_idx + 2 + 2 * a
            d = norm3(sub3(centers[c_idx], centers[s_idx]))
            if arm_overrides and a in arm_overrides:
                st, sp, cp = arm_overrides[a]
            else:
                st, sp, cp = step_body, phase_body + 1, phase_body + 2
            assign(s_idx, st, sp, scale3(d, 56.0), "screw", module, clone_of)
            assign(c_idx, st, cp, scale3(d, 44.0), "cap", module, clone_of)

    # 1) M1: 6 Uprights + 6 Leveling Feet + 6 M8 Hex Locknuts (0..17)
    upright_mod = {
        0: "side_left",
        3: "side_left",
        6: "side_mid",
        9: "side_mid",
        12: "side_right",
        15: "side_right",
    }
    for base_i, mod_id in upright_mod.items():
        assign(base_i, "M1", 0, [0, 0, 120], "profile", mod_id)
        assign(base_i + 2, "M1", 1, [0, 0, -48], "nut", mod_id)
        assign(base_i + 1, "M1", 2, [0, 0, -78], "foot", mod_id)

    # 2) Cabinet Beams (F07..F29) + their TPEA / TPEM joints (18..338)
    i = 18
    while i < 339:
        name = raw_parts[i]["name"]
        code = name.split(" | ")[0]
        assert code.startswith("F"), f"Expected beam at {i}, got {name}"
        next_name = raw_parts[i + 1]["name"]
        is_hidden = "TPEM-308-M6" in next_name
        joint_span = 6 if is_hidden else 14

        if code in ("F11", "F23", "F18"):
            assign(i, "M2a", 0, [-90, 0, 0], "profile", "side_left")
            assign_tpea_or_tpdb(i + 1, "M2a", 1, "side_left")
            assign_tpea_or_tpdb(i + 8, "M2a", 1, "side_left")
        elif code in ("F12", "F13"):
            mod_id = "side_mid" if code == "F12" else "side_right"
            assign(i, "M2b", 1, [0, 0, -65], "profile", mod_id)
            assign_hidden_l(i + 1, "M2b", 0, 2, mod_id, [0, 28, -28])
            assign_hidden_l(i + 4, "M2b", 0, 2, mod_id, [0, -28, -28])
        elif code in ("F19", "F20", "F24", "F25", "F26", "F27", "F28", "F29"):
            mod_id = "side_mid" if code in ("F19", "F24", "F26", "F28") else "side_right"
            bx = -70 if mod_id == "side_mid" else 70
            assign(i, "M2b", 1, [bx, 0, 0], "profile", mod_id)
            assign_tpea_or_tpdb(i + 1, "M2b", 3, mod_id)
            assign_tpea_or_tpdb(i + 8, "M2b", 3, mod_id)
        elif code == "F08":
            assign(i, "I1", 2, [0, -90, 0], "profile", "cross_beams")
            assign_hidden_l(i + 1, "I1", 2, 3, "cross_beams", [28, -32, -28])
            assign_hidden_l(i + 4, "I1", 2, 3, "cross_beams", [-28, -32, -28])
        elif code in ("F07", "F09", "F10", "F14", "F15", "F16", "F17", "F21", "F22"):
            y_dir = -85 if centers[i][1] < 200 else 85
            assign(i, "I1", 1, [0, y_dir, 0], "profile", "cross_beams")
            for j_off in (1, 8):
                s0 = i + j_off
                d1 = norm3(sub3(centers[s0 + 1], centers[s0 + 3]))
                d2 = norm3(sub3(centers[s0 + 4], centers[s0 + 6]))
                bis = norm3(add3(d1, d2))
                assign(s0 + 3, "I1", 4, scale3(d1, 22), "nut", "cross_beams")
                assign(s0 + 6, "I1", 4, scale3(d2, 22), "nut", "cross_beams")
                assign(s0 + 0, "I1", 4, scale3(bis, 44), "angle", "cross_beams")
                assign(s0 + 1, "I1", 5, scale3(d1, 46), "washer", "cross_beams")
                assign(s0 + 4, "I1", 5, scale3(d2, 46), "washer", "cross_beams")
                assign(s0 + 2, "I1", 5, scale3(d1, 76), "screw", "cross_beams")
                assign(s0 + 5, "I1", 5, scale3(d2, 76), "screw", "cross_beams")
        else:
            raise ValueError(f"Unhandled beam {code} at {i}")

        i += 1 + joint_span

    # 3) F30 Top Rear Crossmember (339) -> M4
    assert raw_parts[339]["name"].startswith("F30 |"), raw_parts[339]["name"]
    assign(339, "M4", 0, [0, 75, 0], "profile", "hood")

    # 4) Countertop (340) & 6 Thin L-Clips (347..370) -> I3
    assign(340, "I3", 0, [0, 0, 155], "panel", "countertop")
    for clip_i in range(347, 371, 4):
        d_m5 = norm3(sub3(centers[clip_i + 2], centers[clip_i + 3]))
        assign(clip_i + 3, "I3", 1, scale3(d_m5, 22), "nut", "countertop")
        assign(clip_i + 0, "I3", 2, [round(d_m5[0] * 38, 1), round(d_m5[1] * 38, 1), -38.0], "clip", "countertop")
        assign(clip_i + 2, "I3", 3, scale3(d_m5, 58), "screw", "countertop")
        assign(clip_i + 1, "I3", 4, [0, 0, -56], "screw", "countertop")

    # 5) Left Shelves & 1 mm EVA Strips (341..346) -> I2
    assign(341, "I2", 0, [0, 0, 58], "eva", "left_shelves")
    assign(342, "I2", 0, [0, 0, 58], "eva", "left_shelves")
    assign(344, "I2", 0, [0, 0, 58], "eva", "left_shelves")
    assign(345, "I2", 0, [0, 0, 58], "eva", "left_shelves")
    assign(343, "I2", 1, [0, 0, 130], "panel", "left_shelves")
    assign(346, "I2", 1, [0, 0, 130], "panel", "left_shelves")

    # 6) Left PET Felt Panel + Right J-Hooks (371..398) -> I4
    for k in range(371, 389, 3):
        assign(k + 2, "I4", 0, [-26, 0, 0], "nut", "side_addons")
        assign(k + 0, "I4", 2, [-52, 0, 0], "washer", "side_addons")
        assign(k + 1, "I4", 3, [-86, 0, 0], "screw", "side_addons")
    assign(389, "I4", 1, [-110, 0, 0], "panel", "side_addons")

    for k in range(390, 399, 3):
        assign(k + 2, "I4", 4, [24, 0, 0], "nut", "side_addons")
        assign(k + 0, "I4", 4, [58, 0, 0], "clip", "side_addons")
        assign(k + 1, "I4", 5, [86, 0, 0], "screw", "side_addons")

    # 7) Pegboards x2 + 8x(Spacer, Washer, M5x30, TPAH-M5) (399..432) -> I5
    for board_start, board_idx in ((399, 415), (416, 432)):
        for m in range(board_start, board_idx, 4):
            assign(m + 3, "I5", 0, [0, -28, 0], "nut", "pegboards")
            assign(m + 0, "I5", 1, [0, -56, 0], "spacer", "pegboards")
            assign(m + 1, "I5", 3, [0, -88, 0], "washer", "pegboards")
            assign(m + 2, "I5", 4, [0, -126, 0], "screw", "pegboards")
        assign(board_idx, "I5", 2, [0, -105, 0], "panel", "pegboards")

    # 8) Two Identical 2020 Drawers (433..616) -> M3a / M3b / M3c
    def assign_drawer_parts(base: int, mod_id: str, clone_tag: str | None) -> None:
        assign(base + 0, "M3a", 0, [0, 0, -40], "profile", mod_id, clone_tag)
        assign(base + 2, "M3a", 1, [0, 0, 80], "profile", mod_id, clone_tag)
        assign(base + 16, "M3a", 1, [0, 0, 80], "profile", mod_id, clone_tag)

        assign_end_connector(
            base + 3, 3, "M3a", 0, [-45, 0, 0], mod_id,
            arm_overrides={0: ("M3a", 0, 5), 1: ("M3a", 1, 5), 2: ("M3b", 2, 3)},
            clone_of=clone_tag,
        )
        assign_end_connector(
            base + 17, 3, "M3a", 0, [45, 0, 0], mod_id,
            arm_overrides={0: ("M3a", 0, 5), 1: ("M3a", 1, 5), 2: ("M3b", 2, 3)},
            clone_of=clone_tag,
        )
        assign(base + 86, "M3a", 2, [0, 0, 145], "panel", mod_id, clone_tag)
        assign(base + 1, "M3a", 3, [0, 0, 95], "profile", mod_id, clone_tag)
        assign_end_connector(
            base + 10, 2, "M3a", 3, [-35, 0, 75], mod_id,
            arm_overrides={0: ("M3a", 4, 5), 1: ("M3a", 4, 5)},
            clone_of=clone_tag,
        )
        assign_end_connector(
            base + 24, 2, "M3a", 3, [35, 0, 75], mod_id,
            arm_overrides={0: ("M3a", 4, 5), 1: ("M3a", 4, 5)},
            clone_of=clone_tag,
        )

        assign(base + 30, "M3b", 0, [0, 70, 0], "profile", mod_id, clone_tag)
        assign(base + 31, "M3b", 0, [0, 70, 0], "profile", mod_id, clone_tag)
        assign(base + 32, "M3b", 0, [0, 70, 0], "profile", mod_id, clone_tag)
        assign(base + 59, "M3b", 0, [0, 70, 0], "profile", mod_id, clone_tag)

        for rear_tpdb in (base + 35, base + 42, base + 62, base + 69):
            d1 = norm3(sub3(centers[rear_tpdb + 1], centers[rear_tpdb + 3]))
            d2 = norm3(sub3(centers[rear_tpdb + 4], centers[rear_tpdb + 6]))
            bis = norm3(add3(d1, d2))
            assign(rear_tpdb + 3, "M3b", 0, scale3(d1, 18), "nut", mod_id, clone_tag)
            assign(rear_tpdb + 6, "M3b", 0, scale3(d2, 18), "nut", mod_id, clone_tag)
            assign(rear_tpdb + 0, "M3b", 0, scale3(bis, 34), "angle", mod_id, clone_tag)
            assign(rear_tpdb + 1, "M3b", 1, scale3(d1, 36), "washer", mod_id, clone_tag)
            assign(rear_tpdb + 4, "M3b", 1, scale3(d2, 36), "washer", mod_id, clone_tag)
            assign(rear_tpdb + 2, "M3b", 1, scale3(d1, 60), "screw", mod_id, clone_tag)
            assign(rear_tpdb + 5, "M3b", 1, scale3(d2, 60), "screw", mod_id, clone_tag)

        assign(base + 33, "M3b", 2, [-65, 0, 0], "profile", mod_id, clone_tag)
        assign(base + 60, "M3b", 2, [65, 0, 0], "profile", mod_id, clone_tag)
        assign_hidden_l(base + 56, "M3b", 2, 3, mod_id, [24, -24, 0], clone_of=clone_tag)
        assign_hidden_l(base + 83, "M3b", 2, 3, mod_id, [-24, -24, 0], clone_of=clone_tag)

        assign(base + 34, "M3b", 4, [-65, 0, 30], "profile", mod_id, clone_tag)
        assign(base + 61, "M3b", 4, [65, 0, 30], "profile", mod_id, clone_tag)
        assign(base + 15, "M3b", 4, [0, -72, 0], "screw", mod_id, clone_tag)
        assign(base + 29, "M3b", 4, [0, -72, 0], "screw", mod_id, clone_tag)

        for upper_tpdb in (base + 49, base + 76):
            d1 = norm3(sub3(centers[upper_tpdb + 1], centers[upper_tpdb + 3]))
            d2 = norm3(sub3(centers[upper_tpdb + 4], centers[upper_tpdb + 6]))
            bis = norm3(add3(d1, d2))
            assign(upper_tpdb + 3, "M3b", 5, scale3(d1, 18), "nut", mod_id, clone_tag)
            assign(upper_tpdb + 6, "M3b", 5, scale3(d2, 18), "nut", mod_id, clone_tag)
            assign(upper_tpdb + 0, "M3b", 5, scale3(bis, 34), "angle", mod_id, clone_tag)
            assign(upper_tpdb + 1, "M3b", 5, scale3(d1, 44), "washer", mod_id, clone_tag)
            assign(upper_tpdb + 4, "M3b", 5, scale3(d2, 44), "washer", mod_id, clone_tag)
            assign(upper_tpdb + 2, "M3b", 5, scale3(d1, 68), "screw", mod_id, clone_tag)
            assign(upper_tpdb + 5, "M3b", 5, scale3(d2, 68), "screw", mod_id, clone_tag)

        assign(base + 88, "M3c", 0, [34, 0, 26], "clip", mod_id, clone_tag)
        assign(base + 89, "M3c", 0, [34, 0, 26], "clip", mod_id, clone_tag)
        assign(base + 90, "M3c", 0, [-34, 0, 26], "clip", mod_id, clone_tag)
        assign(base + 91, "M3c", 0, [-34, 0, 26], "clip", mod_id, clone_tag)
        assign(base + 87, "M3c", 1, [0, 0, 125], "panel", mod_id, clone_tag)

    assign_drawer_parts(433, "drawer_lower", clone_tag=None)
    assign_drawer_parts(525, "drawer_middle", clone_tag="drawer_lower")

    # 9) Upper 304 Cup Basket (617..620) -> I6b
    for b_idx in (617, 618, 619, 620):
        assign(b_idx, "I6b", 2, [0, -280, 0], "panel", "basket")

    # 10) Three Tiers of 350 mm DHJY-D-L350 Slides (621..710)
    slide_configs = [
        (621, "drawer_lower", None, +1),
        (636, "drawer_lower", None, -1),
        (651, "drawer_middle", "drawer_lower", +1),
        (666, "drawer_middle", "drawer_lower", -1),
        (681, "basket", None, +1),
        (696, "basket", None, -1),
    ]
    for s_base, mod_id, clone_tag, side_sign in slide_configs:
        for k in (3, 5, 7):
            assign(s_base + k + 1, "I6a", 0, [side_sign * 26, 0, 0], "nut", "slides_outer")
            assign(s_base + k, "I6a", 2, [side_sign * 68, 0, 0], "screw", "slides_outer")
        assign(s_base + 0, "I6a", 1, [side_sign * 48, 0, 0], "rail", "slides_outer")
        assign(s_base + 1, "I6a", 1, [side_sign * 48, 0, 0], "rail", "slides_outer")

        if mod_id != "basket":
            assign(s_base + 2, "M3c", 3, [-side_sign * 44, 0, 0], "rail", mod_id, clone_tag)
            for k in (9, 11, 13):
                assign(s_base + k + 1, "M3c", 2, [-side_sign * 22, 0, 0], "nut", mod_id, clone_tag)
                assign(s_base + k, "M3c", 4, [-side_sign * 66, 0, 0], "screw", mod_id, clone_tag)
        else:
            assign(s_base + 2, "I6b", 2, [-side_sign * 36, -280, 0], "rail", "basket")
            for k in (9, 11, 13):
                assign(s_base + k, "I6b", 2, [-side_sign * 56, -280, 0], "screw", "basket")
                assign(s_base + k + 1, "I6b", 2, [side_sign * 28, -280, 0], "nut", "basket")

    # 11) Lamp Hood Bench Module (M4) & Top Integration (I7) (711..750)
    assign(711, "M4", 0, [-65, 0, 0], "profile", "hood")
    assign(712, "M4", 0, [65, 0, 0], "profile", "hood")
    assign(713, "M4", 0, [0, -75, 0], "profile", "hood")

    assign_end_connector(
        714, 3, "M4", 1, [-45, 45, 0], "hood",
        arm_overrides={0: ("I7", 1, 2), 1: ("M4", 1, 2), 2: ("M4", 1, 2)},
    )
    assign_end_connector(721, 2, "M4", 1, [-45, -45, 0], "hood", arm_overrides={0: ("M4", 1, 2), 1: ("M4", 1, 2)})
    assign_end_connector(
        726, 3, "M4", 1, [45, 45, 0], "hood",
        arm_overrides={0: ("I7", 1, 2), 1: ("M4", 1, 2), 2: ("M4", 1, 2)},
    )
    assign_end_connector(733, 2, "M4", 1, [45, -45, 0], "hood", arm_overrides={0: ("M4", 1, 2), 1: ("M4", 1, 2)})

    assign(739, "M4", 3, [40, 0, 0], "clip", "hood")
    assign(740, "M4", 3, [-40, 0, 0], "clip", "hood")
    assign(741, "M4", 3, [40, 0, 0], "clip", "hood")
    assign(742, "M4", 3, [-40, 0, 0], "clip", "hood")

    for c_i in (743, 745, 747, 749):
        assign(c_i, "M4", 4, [0, 0, -48], "rail", "hood")
        assign(c_i + 1, "M4", 4, [0, 0, -68], "panel", "hood")

    assign(738, "M4", 5, [0, 0, 95], "panel", "hood")

    missing = [idx for idx, rec in enumerate(records) if rec is None]
    assert not missing, f"Unassigned parts ({len(missing)}): {missing[:15]}"

    steps = [
        {
            "id": "M1",
            "group": "bench",
            "badge": "模块 M1",
            "title": "脚杯与 6 根立柱预装（含防松螺母顺序）",
            "subtitle": "所有 6 根 3030 立柱底端均预攻 M8×20 牙，先在桌面装好脚杯防松组合",
            "repeatBadge": "×6 根同法操作（4 短柱 L787 + 2 高柱 L1390）",
            "mode": "bench",
            "showModules": ["side_left", "side_mid", "side_right"],
            "camOverview": {"target": [480, 225, 420], "yaw": -0.62, "pitch": 0.24, "dist": 2150},
            "camMacro": {"target": [15, 15, 36], "yaw": -0.72, "pitch": -0.10, "dist": 195},
            "macroLabel": "微距看 M8 防松螺母顺序",
            "phases": [
                {"name": "① 准备 6 根立柱", "desc": "区分 4 根短柱 F01/F02/F03/F05（L787，仅底端攻 M8）与 2 根后高柱 F04/F06（L1390，双端攻 M8）。"},
                {"name": "② 先套入 M8 防松螺母", "desc": "★ 关键小件顺序：务必先将 6 颗 M8 六角防松螺母拧到脚杯螺杆根部，不能等装完再套！"},
                {"name": "③ 旋入脚杯并向上锁紧螺母", "desc": "将 DABU-D40-M8-L30 脚杯旋入立柱底端 M8 攻丝孔（外露约 25–30 mm），再把 M8 螺母向上紧锁在型材端面防松。"},
            ],
            "bom": [
                "TXCK-H6-3030-L787（底端攻 M8）× 4 根",
                "TXCK-H6-3030-L1390（双端攻 M8）× 2 根",
                "DABU-D40-M8-L30 橡胶蹄脚（含 M8 六角防松螺母）× 6 套",
            ],
            "tip": "脚杯初始先统一拧至相同外露高度（总脚高 45 mm），整机放上地面后再单独微调找平并锁死 M8 螺母。",
            "callouts": [
                {"phase": 1, "pos": [15, 15, 42], "text": "② 先拧 M8 防松螺母到螺杆根部"},
                {"phase": 2, "pos": [15, 15, 15], "text": "③ 旋入脚杯后，螺母向上顶死端面"},
            ],
        },
        {
            "id": "M2a",
            "group": "bench",
            "badge": "模块 M2a",
            "title": "左侧框模块预装（角码 + 垫片四步标准法）",
            "subtitle": "在桌面平铺 F01/F02 与 3 根 L390 纵梁，掌握 TPEA-308-3030-ZP 角码四步顺序",
            "repeatBadge": "左外立面独立框架（X = 0 平面）",
            "mode": "bench",
            "showModules": ["side_left"],
            "camOverview": {"target": [15, 225, 440], "yaw": -1.42, "pitch": 0.14, "dist": 1480},
            "camMacro": {"target": [15, 46, 66], "yaw": -2.18, "pitch": -0.22, "dist": 190},
            "macroLabel": "微距看 TPEA 螺母→角码→垫片→螺钉",
            "phases": [
                {"name": "① 摆放 3 根 L390 纵梁", "desc": "将底纵梁 F11（底面距立柱底端 35 mm 即 Z80）、中加强梁 F23（Z430）、顶纵梁 F18（顶面与短柱齐平 Z832）平放对齐。"},
                {"name": "② 旋入 TPAH-N-8-M6 T 型螺母", "desc": "将 12 颗 T 型螺母横插入槽内并顺时针旋转 90° 卡紧定位（带防转倒钩）。"},
                {"name": "③ 贴合 TPEA-308-3030-ZP 角码本体", "desc": "6 件角码全部朝梁下方安装（确保梁顶面 100% 齐平，不挡台面和层板！），角码定位凸筋卡入型材槽口。"},
                {"name": "④ 套入 M6 平弹垫片组", "desc": "★ 垫片顺序：先套弹簧垫圈再套平垫圈到螺钉上，平垫压在角码腰型孔外侧防压伤铝面、弹垫防松！"},
                {"name": "⑤ 拧紧 M6×14 圆柱头内六角螺钉", "desc": "用 5 mm 内六角扳手先预紧校对 90° 直角，确认对角线相等后再逐一锁死。"},
            ],
            "bom": [
                "TXCK-H6-3030-L390（直切）× 3 根（F11 / F23 / F18）",
                "TPEA-308-3030-ZP 角码套装 × 6 套（含角码 + 12×M6×14 + 12×平弹垫 + 12×TPAH-M6）",
            ],
            "tip": "F11 底纵梁底面距立柱底端必须留 35 mm（Z=80），正好让朝下安装的 TPEA 角码底边与立柱底端齐平，上方腾出完全平整的层板支承面！",
            "callouts": [
                {"phase": 1, "pos": [15, 48, 84], "text": "② T型螺母旋入槽内 90°"},
                {"phase": 2, "pos": [15, 48, 63], "text": "③ TPEA 角码朝下贴紧直角"},
                {"phase": 3, "pos": [15, 51, 75], "text": "④ M6 平垫+弹垫压紧角码外侧"},
                {"phase": 4, "pos": [15, 51, 70], "text": "⑤ M6×14 内六角螺钉锁紧"},
            ],
        },
        {
            "id": "M2b",
            "group": "bench",
            "badge": "模块 M2b",
            "title": "中隔框 & 右侧框双胞胎模块并行预装",
            "subtitle": "两片框架尺寸与滑轨高度 100% 相同！先按模块同步装好 2 组再合拢",
            "repeatBadge": "★ 相同框架 ×2 组并行组装（中隔框 X=450 & 右侧框 X=930）",
            "mode": "bench",
            "showModules": ["side_mid", "side_right"],
            "camOverview": {"target": [700, 225, 620], "yaw": -0.92, "pitch": 0.22, "dist": 2180},
            "camMacro": {"target": [465, 55, 118], "yaw": -2.15, "pitch": -0.05, "dist": 250},
            "macroLabel": "微距看 TPEM 内置件 + F24 朝上角码",
            "phases": [
                {"name": "① 底纵梁槽内预插 TPEM-308-M6 内置件", "desc": "★ 关键顺序：底纵梁 F12/F13 两端使用槽内隐藏 L 型角槽件，必须先将 TPEM 两臂插进立柱与底梁槽口再合拢！"},
                {"name": "② 就位 10 根 L390 纵梁（底/顶/三层滑轨梁）", "desc": "每组按 Z=80(底)、Z=120(下轨)、Z=340(中轨)、Z=620(上轨)、Z=802(顶) 五道高度对齐立柱。"},
                {"name": "③ 锁紧 TPEM-308-M6 机米顶丝", "desc": "合拢 F12/F13 紧贴立柱后，拧紧 8 颗 M6 顶丝（完全隐藏在槽内，0 外凸、绝不干涉层板和滑轨）。"},
                {"name": "④ 其余 16 套 TPEA 角码：放入 T 型螺母", "desc": "在顶梁 F19/F20 与 6 根滑轨梁 F24–F29 节点旋入 32 颗 TPAH-N-8-M6。"},
                {"name": "⑤ 贴合角码（注意 F24/F25 朝上！）", "desc": "★ 防冲突重点：下层滑轨梁 F24/F25 紧挨底梁，其 4 套角码必须装在梁上方！其余 F19/F20/F26–F29 角码均朝下。"},
                {"name": "⑥ 套入 M6 平弹垫片组", "desc": "将 32 组 M6 平垫+弹垫套在螺钉上压紧角码腰型孔。"},
                {"name": "⑦ 锁紧 M6×14 内六角螺钉", "desc": "用卷尺复核三层滑轨梁中心高度（距地面 135 / 355 / 635 mm），确保左右两片框架误差 ≤0.5 mm！"},
            ],
            "bom": [
                "TXCK-H6-3030-L390（直切）× 10 根（每组 5 根：底/下轨/中轨/上轨/顶）",
                "TPEM-308-M6 浇铸内置 L 型角槽件（含 M6 顶丝）× 4 套（F12/F13 两端）",
                "TPEA-308-3030-ZP 角码套装 × 16 套（每组 8 套）",
            ],
            "tip": "因为中隔框和右侧框完全一致，强烈建议把两片框架叠放比对三层滑轨梁高度后再锁死螺钉，可保证抽屉推拉顺滑不偏磨！",
            "callouts": [
                {"phase": 0, "pos": [465, 42, 72], "text": "① 先插 TPEM 内置件再合拢"},
                {"phase": 2, "pos": [465, 42, 82], "text": "③ 拧紧 M6 顶丝（全隐藏 0 外凸）"},
                {"phase": 4, "pos": [465, 50, 166], "text": "⑤ 下轨梁 F24/F25 角码必须朝上装！"},
            ],
        },
        {
            "id": "M3a",
            "group": "bench",
            "badge": "模块 M3a",
            "title": "2020 抽屉模块 ①：前框与长虹亚克力入槽",
            "subtitle": "两层抽屉结构 100% 相同！先单套在桌面拼前框，务必先插亚克力再封顶梁",
            "repeatBadge": "★ 相同抽屉 ×2 套（下抽与中抽按 M3a–M3c 各做一套）",
            "mode": "bench",
            "showModules": ["drawer_lower"],
            "camOverview": {"target": [705, 55, 220], "yaw": -0.35, "pitch": 0.22, "dist": 740},
            "camMacro": {"target": [510, 50, 185], "yaw": -0.58, "pitch": 0.16, "dist": 270},
            "macroLabel": "微距看三通 + 亚克力入槽 + 盖帽",
            "phases": [
                {"name": "① 下前梁 D-01 + 双下三通 TPDH-206-T", "desc": "将下前梁 L383.8 两端套入 2 件 TPDH-206-T 端面三通，从侧面孔拧入 2 颗 M6×12 沉头螺钉锁紧 X 向。"},
                {"name": "② 立起前竖杆 D-03/D-04（Z6 沉孔朝前！）", "desc": "★ 防返工核心：2 根 L150 竖杆在 Z=90 mm 处有 Ø11 沉孔（Z6 孔），必须确保 Ø11 大孔朝前（-Y），拧紧底部 2 颗 Z 向 M6×12 螺钉。"},
                {"name": "③ 垂直滑入 5 mm 长虹亚克力前面板", "desc": "★ 必须在此步插板！将 383×160×5 mm 纯矩形长虹亚克力顺槽向下滑入下前梁顶槽 5 mm（左右距竖杆留 0.4 mm，免切角）。"},
                {"name": "④ 盖合上前梁 D-02 + 双上两通 TPDH-206-B", "desc": "将两通套在上前梁两端，自上而下扣住亚克力顶边 5 mm，与两根前竖杆顶端对齐。"},
                {"name": "⑤ 拧紧上两通 4 颗 M6×12 沉头螺钉", "desc": "用内六角扳手交替锁紧顶部 4 颗沉头螺钉，使整个前框夹紧长虹亚克力且方正无翘曲。"},
                {"name": "⑥ 扣齐前框外露端面盖帽", "desc": "按压扣入两侧及顶部的银色塑料盖帽（保留下三通朝前 -Y 的孔位，待 M3b 锁下侧梁后再扣）。"},
            ],
            "bom": [
                "TXCJ-H6-2020-L383.8（双端攻 M6）× 2 根（每抽）",
                "TXCJ-H6-2020-L150（双端攻 M6 + 侧面 Z6 沉孔）× 2 根（每抽）",
                "TPDH-206-T-ZP 三通 × 2 + TPDH-206-B-ZP 两通 × 2（含全部 M6×12 沉头螺钉与盖帽）",
                "嘉立创 TPNT-T 5 mm 长虹亚克力 383×160 mm（纯矩形免切角）× 1 片（每抽）",
            ],
            "tip": "如果忘了第 ③ 步先把长虹亚克力滑进去就把上前梁封死了，后面只能拆开上两通返工！同时一定检查 L150 的 Z6 沉孔（Ø11 口）朝向前方。",
            "callouts": [
                {"phase": 1, "pos": [503, 40, 235], "text": "② 核对 L150 的 Z6 沉孔朝前！"},
                {"phase": 2, "pos": [705, 45, 220], "text": "③ 先滑入长虹亚克力再封上梁！"},
                {"phase": 5, "pos": [503, 50, 315], "text": "⑥ 拧完 M6×12 沉头螺钉后扣齐盖帽"},
            ],
        },
        {
            "id": "M3b",
            "group": "bench",
            "badge": "模块 M3b",
            "title": "2020 抽屉模块 ②：后框 + 侧梁 + Z6 隐藏锁紧",
            "subtitle": "后框先锁成矩形，再穿入 4 根 330 mm 侧梁；后下角藏 TPDG 内置件、前上侧穿 M6×25",
            "repeatBadge": "★ 相同抽屉 ×2 套（承接 M3a）",
            "mode": "bench",
            "showModules": ["drawer_lower"],
            "camOverview": {"target": [705, 220, 210], "yaw": -2.35, "pitch": 0.34, "dist": 780},
            "camMacro": {"target": [520, 200, 200], "yaw": -0.78, "pitch": 0.24, "dist": 360},
            "macroLabel": "微距看 Z6 隐藏螺钉 & TPDG 内置件",
            "phases": [
                {"name": "① 预组后框（4 根型材 + 4 套 TPDB 螺母/角码）", "desc": "将后下梁 D-05、后上梁 D-06（L383.8）与两根 L80 后竖杆 D-07/D-10 摆成矩形，装入 4 套 TPDB-206-2020 的 T 型螺母 TPAA-N-6-M5 与角码本体。"},
                {"name": "② 锁紧后框 4 套 TPDB（垫片 → M5×10 螺钉）", "desc": "按「M5 垫片在前 → M5×10 螺钉拧入」顺序锁死后框四角，确保后框平直方正。"},
                {"name": "③ 下侧梁 L330 穿接 + 后下 TPDG-206-D5 内置件", "desc": "★ 防挡底板设计：下侧梁 D-08/D-11 后端先插 2 件 TPDG-206-D5 内置 L 型角槽件对接后下梁；前端对齐下三通 TPDH-206-T，从前侧拧入 M6×12 沉头螺钉并扣上最后 2 颗前盖帽！"},
                {"name": "④ 锁紧 TPDG-206-D5 的 M5 机米顶丝", "desc": "拧紧 4 颗 M5 顶丝将下侧梁与后下梁在槽内锁死（槽外 0 凸出，给抽屉底板让出完整净空）。"},
                {"name": "⑤ 上侧梁 L330 对位 + Z6 沉孔穿 M6×25 隐藏螺钉", "desc": "★ 隐藏拉结：上侧梁 D-09/D-12 攻丝端紧贴前竖杆背面 Z=90 处，从前竖杆正面 Z6 沉孔穿入 M6×25 内六角螺钉拧紧（头沉入 0.5 mm 不凸出）。"},
                {"name": "⑥ 后上角 2 套 TPDB-206-2020 锁死上侧梁", "desc": "在后上梁与上侧梁内夹角装 2 套 TPDB（TPAA 螺母 → 角码 → M5 垫片 → M5×10 螺钉），整抽箱体刚性闭环！"},
            ],
            "bom": [
                "TXCJ-H6-2020-L383.8（直切）× 2 + L80（直切）× 2 + L330（单端攻 M6）× 4（每抽）",
                "TPDB-206-2020-ZP 角码套装 × 6 套（每抽，含 TPAA-M5 + 垫片 + M5×10）",
                "TPDG-206-D5 2020 内置 L 型角槽件 × 2 套（每抽，后下角免干涉）",
                "EDLA-S1-M6-L25（M6×25 内六角螺钉）× 2 颗（每抽，锁前上 Z6 孔）",
            ],
            "tip": "下侧梁后下角之所以改用 TPDG-206-D5 内置件而非外露角码，是为了让 12 mm 抽屉底板能直接平放进底框而不必在木板四角切豁口！",
            "callouts": [
                {"phase": 2, "pos": [520, 365, 135], "text": "③ TPDG 内置件藏槽内，不挡底板"},
                {"phase": 4, "pos": [503, 45, 235], "text": "⑤ 前面 Z6 沉孔穿入 M6×25 锁上侧梁"},
                {"phase": 5, "pos": [526, 357, 235], "text": "⑥ 后上角锁 2 套 TPDB（螺母→角码→垫片→螺钉）"},
            ],
        },
        {
            "id": "M3c",
            "group": "bench",
            "badge": "模块 M3c",
            "title": "2020 抽屉模块 ③：底板托块、底板与滑轨内轨",
            "subtitle": "在桌面装齐底板与滑轨内轨（Stage 3），形成拎起来就能插进机柜的成品抽屉模块",
            "repeatBadge": "★ 相同抽屉 ×2 套（做完 2 套待 I6b 推入集成）",
            "mode": "bench",
            "showModules": ["drawer_lower"],
            "camOverview": {"target": [705, 215, 195], "yaw": -0.72, "pitch": 0.42, "dist": 760},
            "camMacro": {"target": [498, 135, 135], "yaw": -1.18, "pitch": 0.22, "dist": 250},
            "macroLabel": "微距看 TPDQ 托块 + 弹珠螺母锁内轨",
            "phases": [
                {"name": "① 卡入 4 颗 TPDQ-206-D-20 原厂底板托块", "desc": "将 4 颗嘉立创标准 2020 托块卡入左右下侧梁内槽（距前缘 70 mm 与 280 mm 处），托面齐平梁下缘上方 4.5 mm。"},
                {"name": "② 平放 12 mm E0 多层板抽屉底板", "desc": "将 382.8×309×12 mm 底板自上而下平放落入 4 颗 TPDQ 托块上（四周留 0.5 mm 间隙不挤胀）。"},
                {"name": "③ 抽屉外槽按入 6 颗 TPAB-N-6-M4 弹珠螺母", "desc": "★ 改用弹珠螺母（不用弹片螺母）：在下侧梁外槽按入 6 颗 2020 弹珠螺母，推至距前缘 37 / 133 / 246 mm 三孔位。"},
                {"name": "④ 对齐拆下的 DHJY-D-L350 滑轨内轨（Stage 3）", "desc": "按下 350 mm 滑轨黑色塑料拨片抽出最内节滑轨，贴合下侧梁外侧面，前端距抽屉最前缘齐平留 2 mm。"},
                {"name": "⑤ 拧入 6 颗 EDDM-M4-L6 超薄扁头螺钉", "desc": "★ 严控螺长与头厚：M4×6 仅伸入 2020 槽 4.2 mm（槽深 6.1 mm 绝不顶底），0.9 mm 超薄扁头绝不刮滑轨滚珠！"},
            ],
            "bom": [
                "TPDQ-206-D-20 2020 层板托块 × 4 颗（每抽）",
                "12 mm E0 多层板抽屉底板 382.8×309×12 mm × 1 块（每抽）",
                "TPAB-N-6-M4 2020 弹珠螺母 × 6 颗 + EDDM-M4-L6 超薄扁头螺钉 × 6 颗（每抽）",
                "DHJY-D-L350 滑轨内轨（从整副滑轨拆下）× 2 条（每抽）",
            ],
            "tip": "按 M3a → M3b → M3c 完整复刻第 2 套抽屉（中层抽屉）放在旁边备用！此时两套抽屉都已装好内轨，后面推入机柜只需 10 秒。",
            "callouts": [
                {"phase": 0, "pos": [508, 110, 123], "text": "① TPDQ-206-D-20 卡入内槽托底板"},
                {"phase": 2, "pos": [496, 173, 135], "text": "③ TPAB-N-6-M4 弹珠螺母入外槽"},
                {"phase": 4, "pos": [489, 173, 135], "text": "⑤ EDDM-M4-L6 超薄螺钉（绝不顶底/不刮轨）"},
            ],
        },
        {
            "id": "M4",
            "group": "bench",
            "badge": "模块 M4",
            "title": "顶部悬挑灯框模块预装（桌面完成全部灯件）",
            "subtitle": "无需登高拧螺丝！先在桌面装好 3030 灯框、托块、LED 铝槽与乳白扩散板",
            "repeatBadge": "独立顶灯总成（完成后在 I7 整体扣上后立柱）",
            "mode": "bench",
            "showModules": ["hood"],
            "camOverview": {"target": [705, 335, 1450], "yaw": -0.78, "pitch": 0.36, "dist": 760},
            "camMacro": {"target": [490, 295, 1450], "yaw": -0.76, "pitch": 0.24, "dist": 260},
            "macroLabel": "微距看 TPER 三通 + TPEZ 托块 + LED 避让",
            "phases": [
                {"name": "① 摆放 4 根双端攻 M8 的 3030 灯框型材", "desc": "后梁 F30（L450）、前梁 F33（L450）、左右悬挑臂 F31/F32（L170）平铺桌面围成 510×230 外框。"},
                {"name": "② 锁紧前两通 TPER-308-B 与后三通 TPER-308-T（X/Y 向）", "desc": "拧入全部水平 X/Y 向 8 颗 M8×16 沉头螺钉。★ 注意：后两颗三通朝下的 Z 轴孔先留空，待 I7 扣到后立柱顶端再锁！"},
                {"name": "③ 扣上水平方向 8 颗 TPER-308 端面盖帽", "desc": "按压扣平前后左右 8 颗侧面盖帽，外立面全封闭美观无外露连接板。"},
                {"name": "④ 卡入 4 颗 TPEZ-308-G 亚克力扩散板托块", "desc": "在左右灯臂 F31/F32 内槽（Y=285 / 380 mm）卡入 4 颗原厂托块，托面精准位于框顶下 8 mm。"},
                {"name": "⑤ 贴装四边 LED 铝槽（内移避让托块）与暖白灯罩", "desc": "前后 374 mm + 左右 140 mm 铝槽距灯臂内移避开 TPEZ 托块（净空 ≥3 mm），内置 24V 暖白灯带并引线至后柱。"},
                {"name": "⑥ 放入 3 mm 乳白亚克力扩散板（446×166×3）", "desc": "将透光率 35%–50% 乳白 PMMA 扩散板自上而下平放至 4 颗 TPEZ 托块上，桌面通电测试亮灯！"},
            ],
            "bom": [
                "TXCK-H6-3030-L450（双端攻 M8）× 2 + L170（双端攻 M8）× 2",
                "TPER-308-T-ZP 三通 × 2 + TPER-308-B-ZP 两通 × 2（含 M8×16 沉头螺钉与盖帽）",
                "TPEZ-308-G 3030 亚克力托块 × 4 颗",
                "3 mm 乳白 PMMA 扩散板 446×166×3 mm × 1 + 24V 暖白 LED 铝槽灯组 × 1 套",
            ],
            "tip": "桌面完成所有灯带走线、焊点测试和扩散板装配后，最后整框托举扣到后高柱顶只需拧 2 颗螺钉，安全省力十倍！",
            "callouts": [
                {"phase": 1, "pos": [465, 435, 1450], "text": "② 后三通先锁 X/Y，留 Z 孔待 I7 扣装"},
                {"phase": 3, "pos": [486, 291, 1448], "text": "④ TPEZ-308-G 托块卡入灯臂内槽"},
                {"phase": 4, "pos": [509, 336, 1449], "text": "⑤ LED 铝槽内移 ≥3 mm 零干涉"},
            ],
        },
        {
            "id": "I1",
            "group": "integrate",
            "badge": "集成 I1",
            "title": "三组侧框集成合拢 + 10 根横梁锁固（含 F08 内置件）",
            "subtitle": "将桌面预装好的左/中/右三片侧框立起，用横梁集成整机刚性骨架",
            "repeatBadge": "集成阶段：3 组侧框模块整体就位",
            "mode": "integrate",
            "integrateModules": {
                "side_left":  {"phase": 0, "vec": [-220, 0, 0]},
                "side_mid":   {"phase": 0, "vec": [0, 0, 0]},
                "side_right": {"phase": 0, "vec": [220, 0, 0]},
            },
            "camOverview": {"target": [480, 225, 460], "yaw": -0.58, "pitch": 0.24, "dist": 2320},
            "camMacro": {"target": [495, 18, 80], "yaw": -0.52, "pitch": -0.12, "dist": 240},
            "macroLabel": "微距看 F08 内置件（下抽 0 干涉）",
            "phases": [
                {"name": "① 竖立三组已预装侧框模块（左 / 中 / 右）", "desc": "将 M2a 左侧框与 M2b 双胞胎中/右侧框分别立起按间距 420 mm（左仓）与 450 mm（右仓）排好。"},
                {"name": "② 放入 9 根常规横梁（左仓 L420×6 + 右仓 L450×3）", "desc": "左仓底 F07/F09、中层板 F21/F22、顶 F14/F16，及右仓底后 F10、顶前 F15、顶后 F17 对齐落位。"},
                {"name": "③ 底前横梁 F08 预插 TPEM-308-M6 内置件并就位", "desc": "★ 防撞抽屉关键：F08 必须用 2 件槽内隐藏 TPEM-308-M6（严禁用外露角码！），确保底面/顶面平齐、下抽拉出 350 mm 零碰撞。"},
                {"name": "④ 拧紧 F08 两端 TPEM 的 M6 顶丝", "desc": "确认中/右立柱间距精确等于 450.0 mm 后，锁紧 4 颗 M6 顶丝。"},
                {"name": "⑤ 其余 9 根横梁：放 T 型螺母 + 贴 18 件 TPEA 角码", "desc": "所有横梁角码全部装在梁下方（确保 Z110、Z460 层板面与 Z832 台面底面 100% 平整无凸起）。"},
                {"name": "⑥ 全部套入 M6 平弹垫片组 + 锁紧 M6×14 螺钉", "desc": "最后用卷尺复测右仓前/后内净宽均为 450.0 ± 0.5 mm（保障三层 350 mm 滑轨 13.1 mm 侧隙！）。"},
            ],
            "bom": [
                "TXCK-H6-3030-L420 × 6 根 + L450 × 4 根（直切）",
                "TPEM-308-M6 内置 L 型角槽件 × 2 套（F08 专用）",
                "TPEA-308-3030-ZP 角码套装 × 18 套",
            ],
            "tip": "锁紧右仓 4 根 L450 横梁前，建议把一块 450 mm 长的型材当量规卡在前/后立柱之间，确保右仓上下前后绝对等宽，避免抽屉发紧。",
            "callouts": [
                {"phase": 2, "pos": [491, 15, 72], "text": "③ F08 必用 TPEM 内置件，下抽 0 干涉！"},
                {"phase": 4, "pos": [240, 15, 72], "text": "⑤ 横梁角码全部朝下，顶面 100% 齐平"},
            ],
        },
        {
            "id": "I2",
            "group": "integrate",
            "badge": "集成 I2",
            "title": "左仓 1 mm EVA 缓冲条 + 双层板落位",
            "subtitle": "利用底梁抬升至 Z80（顶面全平）的新结构，两块完全相同的 E0 层板靠 EVA 防滑自稳",
            "repeatBadge": "2 块同尺寸纯矩形层板 416×426×12 mm（与抽屉底板统一 12 mm，免角码省 8 套）",
            "mode": "integrate",
            "camOverview": {"target": [240, 225, 310], "yaw": -0.78, "pitch": 0.28, "dist": 1150},
            "camMacro": {"target": [240, 22, 114], "yaw": -0.42, "pitch": 0.24, "dist": 290},
            "macroLabel": "微距看 1 mm EVA 防滑缓冲条",
            "phases": [
                {"name": "① 粘贴 4 条 1 mm EVA 减震防滑条", "desc": "擦净下梁 F07/F09（Z=110）与中梁 F21/F22（Z=460）顶面，居中粘贴 4 条 412×16×1 mm 单面背胶 EVA 条。"},
                {"name": "② 平放两块 416×426×12 mm E0 多层板", "desc": "两块尺寸完全一致（与抽屉底板同为 12 mm 厚度，可同店合单下料），平稳落位到 EVA 条上（底面 Z111/Z461、顶面 Z123/Z473，前后各搭接 18 mm，静音防滑）。"},
            ],
            "bom": [
                "1 mm 单面背胶黑色高密 EVA 防滑缓冲条（宽 16 mm × 412 mm）× 4 条",
                "12 mm E0 多层板层板 416×426×12 mm（两块同尺寸，与抽屉底板同厚）× 2 块",
            ],
            "tip": "1 mm EVA 条能吸收型材微小拼缝高度差，杜绝放咖啡豆罐/电子秤时的共振异响，且可随时掀板清洁！",
            "callouts": [
                {"phase": 0, "pos": [240, 21, 111], "text": "① 先贴 1 mm EVA 防滑减震条（412×16×1）"},
                {"phase": 1, "pos": [240, 225, 123], "text": "② 12 mm 层板直接平放压实，前后各搭接 18 mm"},
            ],
        },
        {
            "id": "I3",
            "group": "integrate",
            "badge": "集成 I3",
            "title": "海洋板台面落位 + 6 件薄不锈钢 L 片锁底",
            "subtitle": "取消厚重铝角码，采用 6 件 20×20×2 mm 薄 L 片从下方隐蔽锁紧台面",
            "repeatBadge": "仰视锁底 ×6 处（前后梁各 3 点：X=115 / 405 / 810）",
            "mode": "integrate",
            "camOverview": {"target": [480, 225, 800], "yaw": -0.58, "pitch": 0.28, "dist": 1380},
            "camMacro": {"target": [405, 40, 822], "yaw": -0.55, "pitch": -0.28, "dist": 220},
            "macroLabel": "仰视微距看薄 L 片 + M5×8 + 木螺钉",
            "phases": [
                {"name": "① 海洋板台面（带后柱缺口）自上而下落位", "desc": "将 960×450×18 mm 海洋板后缘两个 32×31 mm 避让缺口对准后高柱 F04/F06，平稳落至 Z832..850。"},
                {"name": "② 顶横梁内槽旋入 6 颗 TPAH-N-8-M5 T 型螺母", "desc": "在顶前梁 F14/F15 后槽与顶后梁 F16/F17 前槽（X=115 / 405 / 810 mm 共 6 点）旋入 M5 T 型螺母。"},
                {"name": "③ 贴合 6 件 20×20×2 mm 304 薄不锈钢 L 片", "desc": "将薄 L 片竖边紧贴横梁槽面、水平边顶紧海洋板底面（无定位凸筋，紧贴不翘）。"},
                {"name": "④ 先拧紧 M5×8 螺钉固定型材侧", "desc": "★ 严禁误用毛毡板的 M5×16！薄 L 片厚仅 2 mm，必须用 M5×8（或 M5×10）锁入 TPAH-N-8-M5，绝不顶底。"},
                {"name": "⑤ 引孔后向上拧入 ST4.8×13 自攻木螺钉", "desc": "压实台面，用 Ø3.2 钻头在 L 片上孔向上引孔 10 mm，再拧入 ST4.8×13（深 11 mm 留 7 mm 绝不钻穿 18 mm 台面！）。"},
            ],
            "bom": [
                "18 mm 海洋板台面 960×450×18 mm（后缘双缺口）× 1 块",
                "20×20×2 mm 304 薄不锈钢 L 片 × 6 片 + M5×8 螺钉 × 6 + ST4.8×13 木螺钉 × 6",
                "TPAH-N-8-M5 3030 T 型螺母 × 6 颗",
            ],
            "tip": "★ 螺钉防混提醒：薄 L 片配 M5×8（伸入槽 6 mm），绝对不要错拿毛毡板用的 M5×16，否则会顶死 9.2 mm 槽底锁不紧！",
            "callouts": [
                {"phase": 1, "pos": [405, 26, 817], "text": "② TPAH-N-8-M5 入顶梁内槽"},
                {"phase": 2, "pos": [405, 40, 821], "text": "③ 20×20×2 薄 L 片顶紧台面底"},
                {"phase": 3, "pos": [405, 29, 817], "text": "④ 先锁 M5×8（严禁用 M5×16！）"},
                {"phase": 4, "pos": [405, 41, 832], "text": "⑤ Ø3.2 引孔后锁 ST4.8×13"},
            ],
        },
        {
            "id": "I4",
            "group": "integrate",
            "badge": "集成 I4",
            "title": "左侧毛毡板（Ø15 大垫片防勒陷）与右侧薄 J 钩",
            "subtitle": "完成左右两侧功能件：毛毡板必须垫大外径平垫片再拧螺钉，防压塌软质纤维",
            "repeatBadge": "左侧 6 点大垫片锁固 + 右侧 3 只 SUS304 挂钩",
            "mode": "integrate",
            "camOverview": {"target": [480, 225, 460], "yaw": -1.15, "pitch": 0.22, "dist": 1820},
            "camMacro": {"target": [0, 22, 445], "yaw": -1.08, "pitch": 0.16, "dist": 240},
            "macroLabel": "微距看毛毡板 Ø15 大垫片顺序",
            "phases": [
                {"name": "① 左侧柱外槽旋入 6 颗 TPAH-N-8-M5", "desc": "在 F01/F02 外槽（Z=95 / 445 / 798 mm，对应底/中/顶梁高度）预置 6 颗 T 型螺母。"},
                {"name": "② 贴合 9 mm 深灰 PET 毛毡板（444×781×9）", "desc": "将预钻 6 个 Ø5.5 通孔（底孔距下沿 47 mm）的毛毡板贴靠左外立面并对齐槽内螺母。"},
                {"name": "③ 垫上 6 片 EPDA-S1W-K-5（Ø15 大外径垫片）", "desc": "★ 必加大垫片！9 mm 毛毡质地偏软，必须在螺钉头与毛毡之间垫上 Ø15 大平垫，增大压紧面积防勒陷撕裂！"},
                {"name": "④ 拧紧 6 颗 M5×16 盘头内六角螺钉", "desc": "依次穿过「Ø15 大垫片 → 9 mm 毛毡」拧入 T 型螺母（手感微压紧即可，勿过度拧凹）。"},
                {"name": "⑤ 右侧装入 3 颗 TPAH-M5 + 3 只薄 J 钩", "desc": "在右上滑轨梁 F29 外槽（Y=110 / 220 / 330）放 T 型螺母并贴上 LC-HGB91-19-ZP2 304 挂钩。"},
                {"name": "⑥ 拧紧 3 颗 M5×8 螺钉固定 J 钩", "desc": "锁死挂钩可挂抹布、刷具或称量勺，外凸仅 21.9 mm 不占地。"},
            ],
            "bom": [
                "9 mm 深灰 PET 毛毡板 444×781×9 mm（底孔距底边 47 mm）× 1 片",
                "EPDA-S1W-K-5（Ø15 大垫片）× 6 + EDLG-S1-M5-L16 × 6 + TPAH-N-8-M5 × 9",
                "LC-HGB91-19-ZP2 304 薄 J 钩 × 3 只 + EDLG-S1-M5-L8 × 3",
            ],
            "tip": "注意底梁抬升至 Z=80 后，毛毡板下排孔中心在 Z=95（距毛毡板底边 47 mm），钻孔前核对尺寸！",
            "callouts": [
                {"phase": 0, "pos": [4, 15, 445], "text": "① TPAH-N-8-M5 入立柱外槽"},
                {"phase": 2, "pos": [-10, 15, 445], "text": "③ 必加 Ø15 大垫片防止螺钉勒陷毛毡！"},
                {"phase": 3, "pos": [-16, 15, 445], "text": "④ M5×16 穿过垫片与毛毡锁紧"},
                {"phase": 5, "pos": [965, 220, 635], "text": "⑥ 右侧薄 J 钩配 M5×8 锁固"},
            ],
        },
        {
            "id": "I5",
            "group": "integrate",
            "badge": "集成 I5",
            "title": "4 mm 亚克力洞洞板（5 层叠片防裂微距！）",
            "subtitle": "最关键的垫片/隔离柱叠装顺序：直锁两根后高柱前槽，架空 20 mm 留挂钩空间",
            "repeatBadge": "5 层精密叠装 ×8 处（先下片后上片，中间留 2 mm 缝）",
            "mode": "integrate",
            "camOverview": {"target": [705, 405, 1155], "yaw": -0.45, "pitch": 0.14, "dist": 980},
            "camMacro": {"target": [465, 405, 897], "yaw": -0.78, "pitch": 0.16, "dist": 180},
            "macroLabel": "微距看 5 层叠片：螺母→隔柱→板→大垫片→螺钉",
            "phases": [
                {"name": "① 后高柱前槽预置 8 颗 TPAH-N-8-M5", "desc": "在 F04（X=465）与 F06（X=945）前槽放 8 颗 M5 T 型螺母，分别推至 Z=897 / 1137 / 1173 / 1413 mm。"},
                {"name": "② 对齐 8 颗 Ø12×20 隔离柱（内孔 Ø5.5）", "desc": "隔离柱贴紧立柱前槽面，为洞洞板背面架空出 20 mm 空间，方便各种标准洞洞板挂钩插挂。"},
                {"name": "③ 放上 2 片 4 mm 亚克力洞洞板（510×274×4）", "desc": "先装下片（底距台面 30 mm，Z880..1154），再装上片（留 2 mm 伸缩缝，Z1156..1430）。"},
                {"name": "④ 正面加垫 8 片 EPDA-S1W-K-5（Ø15 大垫片）", "desc": "★ 防裂铁律：4 mm 亚克力脆性较高，必须在板正面垫 Ø15 大外径平垫片分散压应力，严禁裸螺钉直接拧紧！"},
                {"name": "⑤ 拧入 8 颗 EDLG-S1-M5-L30 圆柱头螺钉", "desc": "★ 严格选 L30（不可用 L35！）：穿过 1.5 垫片 + 4 板 + 20 隔柱 = 25.5 mm，旋入槽内 4.5 mm，远离 9.21 mm 槽底绝不顶底！"},
            ],
            "bom": [
                "4 mm 亚克力洞洞板 510×274×4 mm（Ø6 P25 孔，按 DXF 切割）× 2 片",
                "Ø12×20 mm（内孔 Ø5.5）尼龙/铝隔离柱 × 8 颗",
                "EPDA-S1W-K-5（Ø15 大垫片）× 8 + EDLG-S1-M5-L30 × 8 + TPAH-N-8-M5 × 8",
            ],
            "tip": "组装小技巧：单人操作时可先把「M5×30 螺钉 → Ø15 大垫片 → 穿过洞洞板孔 → 套上 Ø12×20 隔离柱」预穿成串，再对准立柱槽内的 TPAH-N-8-M5 一起旋入！",
            "callouts": [
                {"phase": 0, "pos": [465, 424, 897], "text": "① 槽内：TPAH-N-8-M5"},
                {"phase": 1, "pos": [465, 410, 897], "text": "② 柱前：Ø12×20 隔离柱"},
                {"phase": 2, "pos": [550, 396, 950], "text": "③ 4 mm 亚克力洞洞板"},
                {"phase": 3, "pos": [465, 394, 897], "text": "④ 板前必加 Ø15 大垫片防裂！"},
                {"phase": 4, "pos": [465, 385, 897], "text": "⑤ M5×30 串穿锁入（绝不用 M5×35）"},
            ],
        },
        {
            "id": "I6a",
            "group": "integrate",
            "badge": "集成 I6a",
            "title": "三层滑轨外/中轨锁固（弹珠螺母 + 超薄 M4×8）",
            "subtitle": "在中/右侧框 6 根滑轨梁内槽装齐 3 副 DHJY-D-L350 外/中轨",
            "repeatBadge": "三层 6 条外轨（18 颗弹珠螺母 + 18 颗超薄 M4×8）",
            "mode": "integrate",
            "camOverview": {"target": [705, 220, 380], "yaw": -0.52, "pitch": 0.16, "dist": 1180},
            "camMacro": {"target": [482, 145, 355], "yaw": -0.95, "pitch": 0.14, "dist": 250},
            "macroLabel": "微距看弹珠螺母 + 超薄扁头 M4×8",
            "phases": [
                {"name": "① 按入 18 颗 TPAJ-N-8-M4（3030 弹珠螺母）", "desc": "在 6 根滑轨梁 F24–F29 内槽每根按入 3 颗弹珠螺母，推至距前立柱前缘 Y=77 / 149.5 / 213.5 mm（避开尾部阻尼器）。"},
                {"name": "② 对齐 6 条 DHJY-D-L350 外轨 + 中轨（Stage 1/2）", "desc": "滑轨前端缩进至 Y=42 mm（距立柱前缘 42 mm，与抽屉拉齐），拉出中节露出外轨腰型孔。"},
                {"name": "③ 锁入 18 颗 EDDM-M4-L8 超薄扁头螺钉", "desc": "★ 必用超薄扁头（头高仅 0.9 mm）：绝不与滑轨中节干涉！先微拧测试顺滑度后再逐颗锁死。"},
            ],
            "bom": [
                "DHJY-D-L350 阻尼三节滑轨（外轨+中轨部分）× 3 副（若成品杯篮自带滑轨则装下/中 2 副）",
                "TPAJ-N-8-M4 3030 弹珠螺母 × 18 颗",
                "EDDM-M4-L8 超薄扁头内六角螺钉 × 18 颗",
            ],
            "tip": "嘉立创 3030 凹槽配弹珠螺母定位稳、不滑落；若螺丝头太厚会刮擦滑轨中节，务必认准 EDDM 超薄大扁头！",
            "callouts": [
                {"phase": 0, "pos": [475, 149, 355], "text": "① TPAJ-N-8-M4 弹珠螺母（Y=77/149.5/213.5）"},
                {"phase": 1, "pos": [486, 110, 355], "text": "② 外轨前端定位 Y=42 mm"},
                {"phase": 2, "pos": [482, 149, 355], "text": "③ EDDM-M4-L8（0.9 mm 超薄头不刮轨）"},
            ],
        },
        {
            "id": "I6b",
            "group": "integrate",
            "badge": "集成 I6b",
            "title": "双抽屉模块 & 上层 304 开放杯篮推入集成",
            "subtitle": "将桌面早已预装好的两套抽屉模块与上层沥水杯篮直接滑入滑轨锁合！",
            "repeatBadge": "模块化即插即用：下抽 + 中抽 + 开放沥水杯篮",
            "mode": "integrate",
            "integrateModules": {
                "drawer_lower":  {"phase": 0, "vec": [0, -320, 0]},
                "drawer_middle": {"phase": 1, "vec": [0, -320, 0]},
            },
            "camOverview": {"target": [705, 140, 390], "yaw": -0.62, "pitch": 0.22, "dist": 1280},
            "camMacro": {"target": [505, 220, 635], "yaw": -0.82, "pitch": 0.18, "dist": 320},
            "macroLabel": "微距看杯篮侧板锁内轨（开放沥水）",
            "phases": [
                {"name": "① 推入预装好的下层抽屉模块（M3 成品 #1）", "desc": "拉出下层中轨，将下抽两侧内轨对准中轨槽口沿 +Y 平稳推到底，听到清脆“咔哒”声即自动锁合，底面距 F08 净空 15 mm 零干涉！"},
                {"name": "② 推入预装好的中层抽屉模块（M3 成品 #2）", "desc": "同理推入第二套相同结构的中层抽屉，与下抽保持 30 mm 手指拉手净缝。"},
                {"name": "③ 上层 304 开放式杯篮装内轨并推入集成", "desc": "用 M4×12 扁头螺钉 + M4 防松螺母将内轨锁在 304 网篮侧板后推入上轨；底部保持镂空沥水，下方挂可拆抽拉接水盘，防止残水滴入中层抽屉！"},
            ],
            "bom": [
                "已预装完成的 M3 下层抽屉模块 × 1 + 中层抽屉模块 × 1",
                "成品 304 开放底部沥水杯篮（含底部可拆接水盘）× 1 套",
                "M4×12 扁头螺钉 × 6 + M4 防松螺母 × 6（锁成品杯篮侧板，若自带滑轨则免）",
            ],
            "tip": "杯篮绝不可放在实心木托板上，必须采用底部镂空沥水结构 + 下方独立可拆接水盘，既快干又保护下方开放式中抽不进水！",
            "callouts": [
                {"phase": 0, "pos": [705, 45, 220], "text": "① 下抽模块整体推入锁合（距 F08 净空 15 mm）"},
                {"phase": 1, "pos": [705, 45, 440], "text": "② 中抽模块推入（与下抽留 30 mm 指缝）"},
                {"phase": 2, "pos": [705, 180, 625], "text": "③ 开放底部 304 杯篮 + 可拆接水盘"},
            ],
        },
        {
            "id": "I7",
            "group": "integrate",
            "badge": "集成 I7 · 完工",
            "title": "顶部灯框模块整体扣装 & 整机推拉验收",
            "subtitle": "将 M4 灯框总成直接扣上后高柱顶端，仅需最后 2 颗 M8×16 螺钉与 2 颗顶盖帽即全机完工！",
            "repeatBadge": "整机完工（1465 mm 总高 · 751 个全原厂零件就位）",
            "mode": "integrate",
            "integrateModules": {
                "hood": {"phase": 0, "vec": [0, 0, 175]},
            },
            "camOverview": {"target": [500, 175, 720], "yaw": -0.60, "pitch": 0.21, "dist": 3180},
            "camMacro": {"target": [465, 435, 1450], "yaw": -0.78, "pitch": 0.34, "dist": 220},
            "macroLabel": "微距看三通顶锁 M8×16 + 顶盖帽",
            "phases": [
                {"name": "① 整体托举 M4 灯框总成扣合至 F04/F06 顶端", "desc": "双人或单手扶稳，将桌面预装好的灯框总成后两颗 TPER-308-T 三通下端垂直套入两根后高柱顶端（Z=1435 mm）。"},
                {"name": "② 从顶部穿入最后 2 颗 M8×16 沉头螺钉", "desc": "用 5 mm 内六角扳手穿过三通顶部通孔，向下拧紧至 F04/F06 顶端 M8×20 攻丝孔，悬挑灯框瞬间刚性锁死！"},
                {"name": "③ 扣上最后 2 颗顶部 TPER-308 盖帽 · 全机完工！", "desc": "按压扣平最后 2 颗顶盖帽，将 LED 电源线顺着后高柱背面槽口引入隐藏走线槽，通电亮灯并做整机推拉验收！"},
            ],
            "bom": [
                "已预装完成的 M4 顶部悬挑灯框总成 × 1 套",
                "TPER-308-T 预留的最后 2 颗 M8×16 沉头螺钉 + 2 颗顶部盖帽",
            ],
            "tip": "恭喜完成整机模块化装配！您可以在下方开启「完工交互推拉验收」，或点击顶部「STEP 3D 查看器」进行剖切/爆炸/间隙测量。",
            "callouts": [
                {"phase": 0, "pos": [705, 335, 1450], "text": "① M4 整框垂直落扣至 F04/F06 顶端"},
                {"phase": 1, "pos": [465, 435, 1466], "text": "② 拧紧最后 2 颗顶锁 M8×16 沉头螺钉"},
                {"phase": 2, "pos": [945, 435, 1466], "text": "③ 扣上最后 2 颗顶部盖帽，完工！"},
            ],
        },
    ]

    step_map = {s["id"]: s for s in steps}
    for idx, rec in enumerate(records):
        assert rec is not None
        st = step_map[rec["step"]]
        assert 0 <= rec["phase"] < len(st["phases"]), (
            f"Invalid phase {rec['phase']} for part {idx} ({raw_parts[idx]['name']}) in step {rec['step']}"
        )

    return records, steps


def pack_bundle(raw_parts: list[dict], records: list[dict]) -> str:
    """Pack vertices (Int16 at 0.1 mm), indices, tutorial metadata AND STEP viewer layers/tags."""
    meta = []
    chunks = []
    cursor = 0

    for idx, (p, rec) in enumerate(zip(raw_parts, records)):
        verts = p["vertices"]
        tris = p["triangles"]
        bbox = compute_bbox(verts)
        layer, tags = classify_viewer_layer_and_tags(idx, p, bbox)
        v_move = normalize_viewer_move(p.get("moving"))

        v_ints = []
        for vx, vy, vz in verts:
            v_ints.append(max(-32767, min(32767, int(round(vx * 10.0)))))
            v_ints.append(max(-32767, min(32767, int(round(vy * 10.0)))))
            v_ints.append(max(-32767, min(32767, int(round(vz * 10.0)))))
        v_bytes = struct.pack(f"<{len(v_ints)}h", *v_ints)

        if cursor % 4 != 0:
            pad_len = 4 - (cursor % 4)
            chunks.append(b"\x00" * pad_len)
            cursor += pad_len
        v_off = cursor
        chunks.append(v_bytes)
        cursor += len(v_bytes)

        is_u32 = 1 if len(verts) > 65535 else 0
        flat_tris = [t for tri in tris for t in tri]
        if is_u32:
            if cursor % 4 != 0:
                pad_len = 4 - (cursor % 4)
                chunks.append(b"\x00" * pad_len)
                cursor += pad_len
            i_bytes = struct.pack(f"<{len(flat_tris)}I", *flat_tris)
        else:
            if cursor % 2 != 0:
                chunks.append(b"\x00")
                cursor += 1
            i_bytes = struct.pack(f"<{len(flat_tris)}H", *flat_tris)
        i_off = cursor
        chunks.append(i_bytes)
        cursor += len(i_bytes)

        # Compact tuple:
        # [name, mat, move, vMove, layer, tags, step, phase, vec, role, module, bbox, vOff, vCnt, iOff, tCnt, isU32]
        meta.append([
            p["name"],
            p["material"],
            p.get("moving"),
            v_move,
            layer,
            tags,
            rec["step"],
            rec["phase"],
            rec["vec"],
            rec["role"],
            rec["module"],
            [round(x, 1) for x in bbox],
            v_off,
            len(verts),
            i_off,
            len(tris),
            is_u32,
        ])

    meta_bytes = json.dumps(meta, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    pad = (4 - ((8 + len(meta_bytes)) % 4)) % 4
    header = struct.pack("<II", len(meta_bytes), pad)
    raw_bin = header + meta_bytes + (b"\x00" * pad) + b"".join(chunks)
    gz = gzip.compress(raw_bin, compresslevel=9)
    return base64.b64encode(gz).decode("ascii")


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>咖啡角置物架 v2.3 · 3D 模块化安装教程 &amp; STEP 3D 查看器</title>
  <style>
    :root {
      color-scheme: dark light;
      --bg: #111418;
      --card: #181d24;
      --card-2: #202731;
      --border: #2c3542;
      --fg: #eef2f6;
      --muted: #98a4b3;
      --primary: #3b82f6;
      --primary-fg: #ffffff;
      --accent: #f59e0b;
      --success: #22c55e;
      --danger: #ef4444;
      --warning: #f59e0b;
      --cyan: #06b6d4;
      --violet: #a855f7;
      --link: #60a5fa;
      --shadow: 0 10px 30px rgba(0,0,0,0.42);
      --radius: 10px;
    }
    @media (prefers-color-scheme: light) {
      :root:not(.dark) {
        --bg: #eef1f5;
        --card: #ffffff;
        --card-2: #f5f7fa;
        --border: #d5dce4;
        --fg: #141920;
        --muted: #5a6573;
        --primary: #2563eb;
        --primary-fg: #ffffff;
        --accent: #d97706;
        --success: #16a34a;
        --danger: #dc2626;
        --warning: #d97706;
        --cyan: #0891b2;
        --violet: #7c3aed;
        --link: #2563eb;
        --shadow: 0 8px 24px rgba(15,23,42,0.12);
      }
    }
    html.light {
      --bg: #eef1f5; --card: #ffffff; --card-2: #f5f7fa; --border: #d5dce4;
      --fg: #141920; --muted: #5a6573; --primary: #2563eb; --accent: #d97706;
      --success: #16a34a; --danger: #dc2626; --warning: #d97706; --link: #2563eb;
      --shadow: 0 8px 24px rgba(15,23,42,0.12);
    }
    * { box-sizing: border-box; }
    html, body {
      height: 100%; margin: 0; padding: 0; overflow: hidden;
      background: var(--bg); color: var(--fg);
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", "Segoe UI", sans-serif;
      font-size: 13px; -webkit-font-smoothing: antialiased; user-select: none;
    }

    /* Layout */
    .app { display: flex; width: 100%; height: 100%; overflow: hidden; }
    .stage { position: relative; flex: 1; min-width: 0; display: flex; flex-direction: column; }
    .sidebar {
      width: 386px; flex-shrink: 0; background: var(--card);
      border-left: 1px solid var(--border); display: flex; flex-direction: column; overflow: hidden;
    }
    @media (max-width: 960px) {
      .app { flex-direction: column; }
      .sidebar { width: 100%; height: 46%; border-left: 0; border-top: 1px solid var(--border); }
    }

    /* Primary Feature Switcher Bar */
    .top-bar {
      display: flex; align-items: center; flex-wrap: wrap; gap: 6px; padding: 6px 10px;
      background: var(--card); border-bottom: 1px solid var(--border); z-index: 20;
    }
    .mode-switch {
      display: inline-flex; padding: 2px; border-radius: 8px;
      background: var(--bg); border: 1px solid var(--border); gap: 2px; flex-shrink: 0;
    }
    .mode-btn {
      display: inline-flex; align-items: center; gap: 5px;
      min-block-size: 26px; padding: 3px 11px; border-radius: 6px; border: 0;
      background: transparent; color: var(--muted); font-size: 12px; font-weight: 700;
      cursor: pointer; white-space: nowrap;
    }
    .mode-btn[aria-pressed="true"] {
      background: var(--primary); color: var(--primary-fg);
      box-shadow: 0 2px 6px rgba(37,99,235,0.32);
    }
    .mode-btn:focus-visible { outline: 2px solid var(--primary); outline-offset: 2px; }

    /* Accessible Toolbar Controls (modern-web-guidance: toolbar) */
    .toolbar-ctx { display: contents; }
    .tb-group { display: inline-flex; align-items: center; gap: 3px; flex-shrink: 0; }
    .tb-sep {
      inline-size: 1px; block-size: 16px; margin: 0 3px; flex-shrink: 0;
      border-inline-start: 1px solid var(--border);
    }
    .tb-btn {
      display: inline-flex; align-items: center; justify-content: center; gap: 4px;
      min-inline-size: 26px; min-block-size: 26px; padding: 3px 8px;
      border-radius: 6px; border: 1px solid var(--border);
      background: var(--card-2); color: var(--fg); font-size: 11.5px; font-weight: 500;
      cursor: pointer; white-space: nowrap;
    }
    @media (pointer: coarse) { .tb-btn, .mode-btn { min-inline-size: 36px; min-block-size: 36px; } }
    @media (hover: hover) { .tb-btn:hover { border-color: var(--primary); } }
    @media (prefers-reduced-motion: no-preference) {
      .tb-btn, .mode-btn { transition: background-color 0.14s ease, border-color 0.14s ease, color 0.14s ease; }
    }
    .tb-btn:focus-visible { outline: 2px solid var(--primary); outline-offset: 2px; }
    .tb-btn[aria-pressed="true"] {
      background: var(--primary); border-color: var(--primary); color: var(--primary-fg);
      box-shadow: inset 0 0 0 1px rgba(255,255,255,0.22);
    }
    .tb-btn.accent-btn[aria-pressed="true"] {
      background: var(--accent); border-color: var(--accent); color: #111;
    }
    @media (forced-colors: active) {
      .tb-btn[aria-pressed="true"], .mode-btn[aria-pressed="true"] { background: Highlight; color: HighlightText; border-color: Highlight; }
      .tb-sep { border-color: ButtonText; }
    }
    .sr-only {
      position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px;
      overflow: hidden; clip: rect(0,0,0,0); white-space: nowrap; border: 0;
    }
    .hidden { display: none !important; }

    /* Viewport */
    .viewport { position: relative; flex: 1; min-height: 0; overflow: hidden; }
    canvas { display: block; width: 100%; height: 100%; touch-action: none; cursor: grab; }
    canvas.drag-drawer { cursor: ns-resize; }
    canvas.measure-mode { cursor: crosshair; }
    canvas:active { cursor: grabbing; }

    /* 3D Overlay Pins (Tutorial Callouts & Viewer Issue Pins) */
    #callouts-layer, #pins-layer { position: absolute; inset: 0; pointer-events: none; overflow: hidden; z-index: 10; }
    .callout-pin {
      position: absolute; transform: translate(-50%, -100%);
      padding: 4px 9px; border-radius: 6px; font-size: 11px; font-weight: 600;
      background: rgba(17, 20, 24, 0.90); color: #fef3c7;
      border: 1px solid rgba(245, 158, 11, 0.85);
      box-shadow: 0 4px 14px rgba(0,0,0,0.45);
      white-space: nowrap; pointer-events: none;
    }
    .callout-pin::after {
      content: ""; position: absolute; left: 50%; top: 100%; transform: translateX(-50%);
      border: 5px solid transparent; border-top-color: rgba(245, 158, 11, 0.85);
    }
    .pin-marker {
      position: absolute; transform: translate(-50%, -50%);
      pointer-events: auto; display: inline-flex; align-items: center; gap: 3px;
      padding: 2px 7px; border-radius: 999px; color: #fff; font-weight: 700; font-size: 11px;
      border: 1.5px solid rgba(255,255,255,0.88); box-shadow: 0 3px 10px rgba(0,0,0,0.4);
      cursor: pointer;
    }
    .pin-marker:hover { transform: translate(-50%, -50%) scale(1.14); z-index: 30; }
    .pin-marker.active { transform: translate(-50%, -50%) scale(1.22); z-index: 35; box-shadow: 0 0 0 3px rgba(255,255,255,0.9), 0 4px 12px rgba(0,0,0,0.5); }

    /* Tutorial Top Compact HUD */
    .hud-top {
      position: absolute; top: 10px; left: 10px; right: 10px;
      display: flex; align-items: center; justify-content: space-between; gap: 8px;
      pointer-events: none; z-index: 12; flex-wrap: wrap;
    }
    .phase-hud {
      pointer-events: auto; max-width: 560px;
      background: color-mix(in srgb, var(--card) 92%, transparent);
      backdrop-filter: blur(8px); border: 1px solid var(--border);
      border-radius: 8px; padding: 6px 10px; box-shadow: var(--shadow);
      display: flex; align-items: center; gap: 8px; flex-wrap: wrap;
    }
    .phase-hud-head { display: inline-flex; align-items: center; gap: 6px; }
    .badge {
      display: inline-flex; align-items: center; padding: 1px 7px; border-radius: 999px;
      font-size: 11px; font-weight: 700; letter-spacing: 0.02em; white-space: nowrap;
    }
    .badge-bench { background: rgba(59,130,246,0.2); color: #60a5fa; border: 1px solid rgba(59,130,246,0.45); }
    .badge-int { background: rgba(34,197,94,0.2); color: #4ade80; border: 1px solid rgba(34,197,94,0.45); }
    .badge-repeat { background: rgba(245,158,11,0.18); color: #fbbf24; border: 1px solid rgba(245,158,11,0.45); }
    html.light .badge-bench { color: #1d4ed8; }
    html.light .badge-int { color: #15803d; }
    html.light .badge-repeat { color: #b45309; }
    .hud-title { font-size: 12.5px; font-weight: 700; color: var(--fg); }
    .hud-active-phase {
      padding: 2px 8px; border-radius: 5px;
      background: rgba(245, 158, 11, 0.14); border-left: 3px solid var(--accent);
      font-size: 11.5px; line-height: 1.35; color: var(--fg);
    }
    .hud-active-phase strong { color: var(--accent); }
    .legend-pill {
      pointer-events: auto; display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
      background: color-mix(in srgb, var(--card) 90%, transparent);
      backdrop-filter: blur(8px); border: 1px solid var(--border);
      border-radius: 8px; padding: 5px 9px; font-size: 11px; color: var(--muted);
    }
    .dot { width: 9px; height: 9px; border-radius: 50%; display: inline-block; margin-right: 4px; vertical-align: middle; }

    /* Viewer HUD Stack (Clash Pill + Issue Detail + Measure Banner) */
    .v-hud-stack {
      position: absolute; top: 10px; left: 10px; max-width: 430px;
      display: flex; flex-direction: column; gap: 8px; pointer-events: none; z-index: 14;
    }
    .v-pill {
      pointer-events: auto; display: inline-flex; align-items: center; gap: 8px; align-self: flex-start;
      padding: 6px 11px; border-radius: 8px; font-size: 12px;
      background: color-mix(in srgb, var(--card) 94%, transparent);
      border: 1px solid var(--border); box-shadow: var(--shadow); backdrop-filter: blur(8px);
    }
    .v-card {
      pointer-events: auto; padding: 10px 12px; border-radius: 9px; font-size: 12px; line-height: 1.5;
      background: color-mix(in srgb, var(--card) 96%, transparent);
      border: 1px solid var(--border); box-shadow: var(--shadow); backdrop-filter: blur(8px);
      display: flex; flex-direction: column; gap: 7px;
    }
    .v-bottom-bar {
      position: absolute; left: 10px; right: 10px; bottom: 10px; z-index: 12;
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px;
      padding: 7px 12px; border-radius: 9px; font-size: 11.5px;
      background: color-mix(in srgb, var(--card) 93%, transparent);
      border: 1px solid var(--border); backdrop-filter: blur(8px);
    }
    @keyframes pulseBorder { 0%,100% { border-color: rgba(239,68,68,0.9); } 50% { border-color: rgba(239,68,68,0.3); } }
    .clash-pulse { animation: pulseBorder 1.1s ease-in-out infinite; }

    /* Tutorial Bottom Playback Dock */
    .dock {
      position: absolute; left: 12px; right: 12px; bottom: 12px; z-index: 12;
      background: color-mix(in srgb, var(--card) 94%, transparent);
      backdrop-filter: blur(10px); border: 1px solid var(--border);
      border-radius: 12px; padding: 10px 14px; box-shadow: var(--shadow);
      display: flex; flex-direction: column; gap: 8px;
    }
    .dock-row { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
    .play-btn {
      min-width: 34px; height: 30px; padding: 0 11px; border-radius: 7px;
      border: 1px solid var(--border); background: var(--card-2); color: var(--fg);
      font-size: 12px; font-weight: 600; cursor: pointer; display: inline-flex; align-items: center; justify-content: center; gap: 5px;
    }
    .play-btn.primary { background: var(--primary); border-color: var(--primary); color: var(--primary-fg); }
    .play-btn:focus-visible { outline: 2px solid var(--primary); outline-offset: 2px; }
    @media (hover: hover) { .play-btn:hover { border-color: var(--primary); } }

    .speed-group { display: inline-flex; border: 1px solid var(--border); border-radius: 7px; overflow: hidden; }
    .speed-btn {
      padding: 5px 8px; background: var(--card-2); color: var(--muted); border: 0;
      font-size: 11px; font-weight: 600; cursor: pointer;
    }
    .speed-btn[aria-pressed="true"] { background: var(--primary); color: var(--primary-fg); }

    /* Brand-Consistent Native Range Slider (modern-web-guidance: slider) */
    .slider-wrap { flex: 1; min-width: 160px; display: flex; align-items: center; gap: 10px; }
    input[type="range"].timeline-slider {
      --slider-track-size: 6px;
      --slider-thumb-size: 16px;
      --slider-track-radius: 999px;
      --slider-thumb-radius: 50%;
      --slider-track-color: #3a4556;
      --slider-fill-color: var(--accent);
      --slider-thumb-color: #fbbf24;
      --slider-direction: to right;
      --attr-min: 0;
      --attr-max: 1000;
      --control-value: 0;
      --slider-progress: calc(progress(var(--control-value), var(--attr-min), var(--attr-max)) * 100%);
      appearance: none; -webkit-appearance: none;
      inline-size: 100%; block-size: 28px; margin: 0; padding: 0; border: 0;
      background: transparent; cursor: pointer;
    }
    @supports not (opacity: progress(1, 0, 100)) {
      input[type="range"].timeline-slider {
        --slider-progress: calc((var(--control-value) - var(--attr-min)) / (var(--attr-max) - var(--attr-min)) * 100%);
      }
    }
    html.light input[type="range"].timeline-slider { --slider-track-color: #cbd5e1; }
    input[type="range"].timeline-slider::-webkit-slider-runnable-track {
      block-size: var(--slider-track-size); border: 0; border-radius: var(--slider-track-radius);
      background: linear-gradient(var(--slider-direction), var(--slider-fill-color) var(--slider-progress), var(--slider-track-color) var(--slider-progress));
    }
    input[type="range"].timeline-slider::-webkit-slider-thumb {
      -webkit-appearance: none; appearance: none;
      inline-size: var(--slider-thumb-size); block-size: var(--slider-thumb-size);
      margin-block-start: calc((var(--slider-track-size) - var(--slider-thumb-size)) / 2);
      border: 2px solid #fff; border-radius: var(--slider-thumb-radius);
      background: var(--slider-thumb-color); box-shadow: 0 2px 6px rgba(0,0,0,0.4);
    }
    input[type="range"].timeline-slider::-moz-range-track {
      block-size: var(--slider-track-size); border: 0; border-radius: var(--slider-track-radius);
      background: var(--slider-track-color);
    }
    input[type="range"].timeline-slider::-moz-range-progress {
      block-size: var(--slider-track-size); border-radius: var(--slider-track-radius);
      background: var(--slider-fill-color);
    }
    input[type="range"].timeline-slider::-moz-range-thumb {
      inline-size: var(--slider-thumb-size); block-size: var(--slider-thumb-size);
      border: 2px solid #fff; border-radius: var(--slider-thumb-radius);
      background: var(--slider-thumb-color);
    }
    input[type="range"].timeline-slider:focus-visible { outline: 2px solid var(--primary); outline-offset: 4px; }

    .phase-pills { display: flex; flex-wrap: wrap; gap: 4px; }
    .phase-pill {
      padding: 3px 8px; border-radius: 999px;
      border: 1px solid var(--border); background: var(--card-2); color: var(--muted);
      font-size: 11px; font-weight: 500; cursor: pointer;
    }
    .phase-pill.done { color: var(--fg); border-color: rgba(34,197,94,0.45); background: rgba(34,197,94,0.10); }
    .phase-pill.active { color: #111; background: var(--accent); border-color: var(--accent); font-weight: 700; }

    .pull-bar {
      display: none; align-items: center; gap: 10px; padding-top: 6px;
      border-top: 1px dashed var(--border); font-size: 11px; color: var(--muted); flex-wrap: wrap;
    }
    .pull-bar.visible { display: flex; }
    .pull-item { display: inline-flex; align-items: center; gap: 6px; }
    .pull-item input[type="range"] { width: 92px; accent-color: var(--primary); }
    .part-readout {
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 11px; color: var(--muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
    }

    /* Sidebar Shared & Mode Panes */
    .sb-head {
      padding: 11px 14px; border-bottom: 1px solid var(--border);
      display: flex; flex-direction: column; gap: 6px; flex-shrink: 0;
    }
    .sb-head-top { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
    .sb-brand { font-size: 13.5px; font-weight: 700; }
    .sb-progress-bar { height: 5px; border-radius: 999px; background: var(--card-2); overflow: hidden; }
    .sb-progress-fill { height: 100%; background: linear-gradient(90deg, var(--primary), var(--success)); width: 6.7%; transition: width 0.2s ease; }

    .sb-tabs { display: grid; border-bottom: 1px solid var(--border); flex-shrink: 0; }
    .sb-tabs.cols-2 { grid-template-columns: 1fr 1fr; }
    .sb-tabs.cols-4 { grid-template-columns: repeat(4, 1fr); }
    .sb-tab {
      padding: 8px 6px; border: 0; border-bottom: 2px solid transparent;
      background: transparent; color: var(--muted); font-size: 12px; font-weight: 600; cursor: pointer;
    }
    .sb-tab[aria-selected="true"] { color: var(--fg); border-bottom-color: var(--primary); }

    .sb-body { flex: 1; overflow-y: auto; padding: 12px 13px; display: flex; flex-direction: column; gap: 11px; }
    .sb-body::-webkit-scrollbar { width: 6px; }
    .sb-body::-webkit-scrollbar-thumb { background: rgba(148,163,184,0.3); border-radius: 3px; }

    .detail-box {
      background: var(--card-2); border: 1px solid var(--border); border-radius: 9px; padding: 10px 11px;
      display: flex; flex-direction: column; gap: 8px;
    }
    .detail-box h3 { margin: 0; font-size: 11.5px; font-weight: 700; color: var(--muted); letter-spacing: 0.03em; }
    .seq-list { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 6px; }
    .seq-item {
      padding: 7px 9px; border-radius: 7px; border: 1px solid var(--border); background: var(--card);
      cursor: pointer; display: flex; flex-direction: column; gap: 2px;
    }
    .seq-item.active { border-color: var(--accent); background: rgba(245,158,11,0.12); }
    .seq-item-title { font-weight: 700; font-size: 12px; color: var(--fg); }
    .seq-item.active .seq-item-title { color: var(--accent); }
    .seq-item-desc { font-size: 11.5px; color: var(--muted); line-height: 1.5; }
    .bom-list { margin: 0; padding-left: 16px; display: flex; flex-direction: column; gap: 4px; font-size: 11.5px; color: var(--fg); line-height: 1.45; }
    .tip-box {
      padding: 9px 11px; border-radius: 8px;
      background: rgba(239,68,68,0.11); border: 1px solid rgba(239,68,68,0.38);
      font-size: 11.5px; line-height: 1.5; color: var(--fg);
    }
    .tip-box strong { color: #f87171; }
    html.light .tip-box strong { color: #dc2626; }

    /* Step Nav Tree & Viewer Cards */
    .group-header {
      font-size: 11px; font-weight: 700; color: var(--muted); letter-spacing: 0.04em;
      padding: 6px 2px 2px; border-bottom: 1px solid var(--border);
    }
    .step-card, .issue-card {
      padding: 8px 10px; border-radius: 8px; border: 1px solid var(--border); background: var(--card-2);
      cursor: pointer; display: flex; flex-direction: column; gap: 4px;
    }
    .step-card { flex-direction: row; align-items: flex-start; gap: 8px; }
    .step-card.active, .issue-card.active { border-color: var(--primary); background: rgba(59,130,246,0.13); }
    .issue-card.done { opacity: 0.68; }
    .step-card-num {
      width: 24px; height: 24px; border-radius: 6px; flex-shrink: 0;
      display: inline-flex; align-items: center; justify-content: center;
      font-size: 11px; font-weight: 700; background: var(--card); border: 1px solid var(--border);
    }
    .step-card.active .step-card-num { background: var(--primary); border-color: var(--primary); color: #fff; }
    .step-card.checked .step-card-num { background: var(--success); border-color: var(--success); color: #fff; }
    .step-card-info { min-width: 0; flex: 1; }
    .step-card-title { font-size: 12px; font-weight: 600; color: var(--fg); line-height: 1.35; }
    .step-card-sub { font-size: 11px; color: var(--muted); margin-top: 2px; line-height: 1.35; }

    /* Viewer Utility Grids & Inputs */
    .row-between { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
    .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
    .grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; }
    .grid-4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 5px; }
    .v-btn {
      padding: 5px 8px; border-radius: 6px; border: 1px solid var(--border);
      background: var(--card); color: var(--fg); font-size: 11.5px; font-weight: 500; cursor: pointer;
    }
    .v-btn.primary { background: var(--primary); border-color: var(--primary); color: #fff; font-weight: 600; }
    .v-btn:hover { border-color: var(--primary); }
    .v-link { background: none; border: 0; padding: 0; color: var(--link); font-size: 11.5px; cursor: pointer; }
    .v-link:hover { text-decoration: underline; }
    .v-range { width: 100%; accent-color: var(--primary); cursor: pointer; }
    .v-chk-row { display: flex; align-items: center; justify-content: space-between; cursor: pointer; font-size: 12px; color: var(--muted); }
    .v-chk-row input { accent-color: var(--primary); }
    .layer-item {
      display: flex; align-items: center; gap: 6px; padding: 6px 8px; border-radius: 6px;
      border: 1px solid var(--border); background: var(--card); font-size: 11.5px; cursor: pointer;
    }
    .layer-item input { accent-color: var(--primary); margin: 0; }
    .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }
    .disabled-area { opacity: 0.45; pointer-events: none; }

    #loading {
      position: absolute; inset: 0; z-index: 40;
      display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 8px;
      background: var(--bg);
    }
  </style>
</head>
<body>
  <div class="app">
    <main class="stage">
      <!-- Unified Top Bar: Primary Mode Switcher + Context Toolbar -->
      <div class="top-bar" role="toolbar" focusgroup="toolbar wrap" aria-label="主模式切换与 3D 视图控制" aria-controls="glcanvas">
        <!-- Primary Feature Switcher -->
        <div class="mode-switch" role="group" aria-label="主要功能切换">
          <button type="button" id="mode-tutorial" class="mode-btn" aria-pressed="true" title="分 15 步模块化组装动画，看清垫片、螺母与小部件顺序">🧩 模块化安装教程</button>
          <button type="button" id="mode-viewer" class="mode-btn" aria-pressed="false" title="全机自由审图：9 项验收气泡、实时碰撞、剖切爆炸、双零件量间隙、图层管理">🔍 STEP 3D 查看器</button>
        </div>

        <span class="tb-sep" role="separator" aria-orientation="vertical"></span>

        <!-- Tutorial Mode Toolbar Controls -->
        <div id="tb-tutorial" class="toolbar-ctx">
          <div class="tb-group" role="group" aria-label="镜头焦点">
            <button type="button" id="btn-cam-overview" class="tb-btn" aria-pressed="true" title="回到本步模块全景视角">模块全景</button>
            <button type="button" id="btn-cam-macro" class="tb-btn accent-btn" aria-pressed="false" title="拉近特写查看垫片、螺母、螺钉安装顺序">🔍 微距看小件</button>
          </div>
          <span class="tb-sep" role="separator" aria-orientation="vertical"></span>
          <div class="tb-group" role="group" aria-label="标准视角">
            <button type="button" class="tb-btn ortho-btn" data-view="iso">等轴测</button>
            <button type="button" class="tb-btn ortho-btn" data-view="front">正视</button>
            <button type="button" class="tb-btn ortho-btn" data-view="right">右视</button>
            <button type="button" class="tb-btn ortho-btn" data-view="rear">后视</button>
            <button type="button" class="tb-btn ortho-btn" data-view="bottom">仰视</button>
          </div>
          <span class="tb-sep" role="separator" aria-orientation="vertical"></span>
          <div class="tb-group" role="group" aria-label="教程辅助显示">
            <button type="button" id="btn-ghost-ctx" class="tb-btn" aria-pressed="false" title="在模块工作台模式下叠加半透明整机虚影">参考虚影</button>
            <button type="button" id="btn-trails" class="tb-btn" aria-pressed="true" title="显示每个零件飞入就位的虚线引导轨迹">轨迹线</button>
            <button type="button" id="btn-callouts" class="tb-btn" aria-pressed="true" title="显示关键小部件的 3D 顺序提示标牌">顺序标牌</button>
            <button type="button" id="btn-xray" class="tb-btn" aria-pressed="false" title="将型材设为半透明以便透视观察槽内螺母与内置件">透视看槽</button>
          </div>
        </div>

        <!-- Viewer Mode Toolbar Controls -->
        <div id="tb-viewer" class="toolbar-ctx hidden">
          <div class="tb-group" role="group" aria-label="审图交互工具">
            <button type="button" id="v-tool-orbit" class="tb-btn" aria-pressed="true" title="左键旋转，右键/Shift 平移，滚轮缩放（Alt+拖动直接拉抽屉）">旋转视角</button>
            <button type="button" id="v-tool-pull" class="tb-btn" aria-pressed="false" title="直接在 3D 画面拖动抽屉或杯篮前后滑动">拉抽屉</button>
            <button type="button" id="v-tool-measure" class="tb-btn" aria-pressed="false" title="依次点击零件 A 与零件 B 测量三轴净距或重叠量">量间隙</button>
          </div>
          <span class="tb-sep" role="separator" aria-orientation="vertical"></span>
          <div class="tb-group" role="group" aria-label="验收导览">
            <button type="button" id="v-toggle-pins" class="tb-btn" aria-pressed="true" title="显示或隐藏 9 项 3D 验收气泡">验收气泡</button>
            <button type="button" id="v-prev-issue" class="tb-btn" title="上一项验收">◀</button>
            <button type="button" id="v-next-issue" class="tb-btn" title="下一项验收">下一项 ▶</button>
          </div>
          <span class="tb-sep" role="separator" aria-orientation="vertical"></span>
          <div class="tb-group" role="group" aria-label="审图标准视角">
            <button type="button" class="tb-btn ortho-btn" data-view="iso">等轴测</button>
            <button type="button" class="tb-btn ortho-btn" data-view="front">正视</button>
            <button type="button" class="tb-btn ortho-btn" data-view="right">右视</button>
            <button type="button" class="tb-btn ortho-btn" data-view="rear">后视</button>
            <button type="button" class="tb-btn ortho-btn" data-view="top">俯视</button>
          </div>
        </div>

        <span class="tb-sep" role="separator" aria-orientation="vertical"></span>
        <button type="button" id="btn-theme" class="tb-btn" aria-pressed="false" title="切换浅色/深色主题">浅/深色</button>
      </div>
      <p id="tb-status" class="sr-only" role="status" aria-live="polite"></p>

      <!-- Shared WebGL2 3D Viewport -->
      <div class="viewport" id="viewport-wrap">
        <canvas id="glcanvas"></canvas>
        <div id="callouts-layer"></div>
        <div id="pins-layer" class="hidden"></div>

        <div id="loading">
          <div style="font-size:14px;font-weight:700;">正在加载 751 个嘉立创原厂 3D 部件（双模式共享实模）…</div>
          <div id="load-status" style="font-size:12px;color:var(--muted);font-family:monospace;">初始化 WebGL2</div>
        </div>

        <!-- ==================== TUTORIAL OVERLAYS ==================== -->
        <div id="tut-overlays">
          <div class="hud-top">
            <div class="phase-hud">
              <div class="phase-hud-head">
                <span id="hud-badge" class="badge badge-bench">模块 M1</span>
                <span id="hud-title" class="hud-title">脚杯与 6 根立柱预装</span>
              </div>
              <div id="hud-phase-box" class="hud-active-phase">
                <strong id="hud-phase-name">① 准备 6 根立柱</strong>
              </div>
            </div>
            <div class="legend-pill">
              <span><i class="dot" style="background:#f59e0b"></i>正在装配</span>
              <span><i class="dot" style="background:#06b6d4"></i>垫片/隔柱</span>
              <span><i class="dot" style="background:#a855f7"></i>槽内螺母/内置件</span>
              <span><i class="dot" style="background:#22c55e"></i>EVA条</span>
            </div>
          </div>

          <div class="dock">
            <div class="dock-row">
              <button type="button" id="btn-prev-step" class="play-btn">◀ 上一步</button>
              <button type="button" id="btn-play" class="play-btn primary">⏸ 暂停</button>
              <button type="button" id="btn-replay" class="play-btn">↺ 重播</button>
              <button type="button" id="btn-next-step" class="play-btn">下一步 ▶</button>
              <div class="speed-group" role="group" aria-label="播放倍速">
                <button type="button" class="speed-btn" data-speed="0.45" aria-pressed="false">0.5× 慢放</button>
                <button type="button" class="speed-btn" data-speed="1" aria-pressed="true">1×</button>
                <button type="button" class="speed-btn" data-speed="1.8" aria-pressed="false">2×</button>
              </div>
              <div class="slider-wrap">
                <label for="step-timeline" class="sr-only">本步装配动画进度</label>
                <input id="step-timeline" class="timeline-slider" type="range" min="0" max="1000" step="1" value="0" aria-valuetext="0%" />
                <span id="timeline-pct" class="mono" style="font-size:12px;min-width:38px;text-align:right;">0%</span>
              </div>
            </div>
            <div id="phase-pills" class="phase-pills"></div>
            <div id="pull-bar" class="pull-bar">
              <strong style="color:var(--success);">🎉 完工交互推拉测试：</strong>
              <label class="pull-item">下抽 <input id="t-pull-lower" type="range" min="0" max="350" value="0" /> <span id="t-v-pull-lower">0</span>mm</label>
              <label class="pull-item">中抽 <input id="t-pull-middle" type="range" min="0" max="350" value="0" /> <span id="t-v-pull-middle">0</span>mm</label>
              <label class="pull-item">杯篮 <input id="t-pull-basket" type="range" min="0" max="350" value="0" /> <span id="t-v-pull-basket">0</span>mm</label>
            </div>
            <div id="part-readout" class="part-readout">
              左键旋转 · 右键/Shift 平移 · 滚轮缩放 · 点击 3D 零件查看型号与所在模块
            </div>
          </div>
        </div>

        <!-- ==================== STEP 3D VIEWER OVERLAYS ==================== -->
        <div id="viewer-overlays" class="hidden">
          <div class="v-hud-stack">
            <div id="v-clash-pill" class="v-pill">
              <span id="v-clash-dot" class="dot" style="background:var(--success);margin:0;"></span>
              <span id="v-clash-summary" style="font-weight:600;">正在检测全机碰撞…</span>
              <button type="button" id="v-jump-clash" class="v-btn hidden" style="padding:2px 7px;background:var(--danger);border-color:var(--danger);color:#fff;">聚焦</button>
            </div>

            <div id="v-issue-card" class="v-card hidden">
              <div class="row-between">
                <div style="display:flex;align-items:center;gap:6px;min-width:0;">
                  <span id="v-idc-badge" class="badge" style="color:#fff;"></span>
                  <strong id="v-idc-title" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;"></strong>
                </div>
                <button type="button" id="v-idc-close" class="v-link" style="color:var(--muted);font-size:13px;">✕</button>
              </div>
              <div id="v-idc-problem" style="color:var(--muted);font-size:11.5px;"></div>
              <div style="padding:7px 9px;border-radius:7px;background:var(--card-2);border:1px solid var(--border);font-size:11.5px;">
                <div style="font-weight:700;color:var(--success);margin-bottom:2px;">已落地整改与验收结果</div>
                <div id="v-idc-fix"></div>
              </div>
              <div class="row-between">
                <label style="display:inline-flex;align-items:center;gap:5px;font-size:11.5px;color:var(--muted);cursor:pointer;">
                  <input id="v-idc-check" type="checkbox" style="accent-color:var(--primary);" />
                  <span>标记此项已确认</span>
                </label>
                <div style="display:flex;gap:6px;">
                  <button type="button" id="v-idc-action" class="v-btn primary hidden"></button>
                  <button type="button" id="v-idc-next" class="v-btn">下一项 →</button>
                </div>
              </div>
            </div>

            <div id="v-measure-banner" class="v-card hidden" style="border-color:var(--primary);">
              <div class="row-between">
                <strong>双零件间隙 / 错位测量</strong>
                <button type="button" id="v-clear-measure" class="v-link">清除</button>
              </div>
              <div id="v-measure-body" class="mono" style="font-size:11.5px;color:var(--muted);">请依次点击零件 A 与零件 B…</div>
            </div>
          </div>

          <div class="v-bottom-bar">
            <div id="v-part-info" class="mono" style="min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1;">
              v2.3 原厂实模 751 件 · 点击 #1–#9 验收 · Alt+拖拉抽屉 · 双击聚焦
            </div>
            <div style="display:flex;gap:10px;color:var(--muted);flex-shrink:0;">
              <span><i class="dot" style="background:#16a34a"></i>P0 已清零</span>
              <span><i class="dot" style="background:#0284c7"></i>P1 已升级</span>
              <span><i class="dot" style="background:#7c3aed"></i>P2 已标件化</span>
              <span><i class="dot" style="background:#1565c0"></i>20/30端面件</span>
            </div>
          </div>
        </div>
      </div>
    </main>

    <!-- ==================== RIGHT SIDEBAR (DUAL-MODE) ==================== -->
    <aside class="sidebar">
      <!-- SIDEBAR MODE 1: TUTORIAL -->
      <div id="sb-tutorial" style="display:flex;flex-direction:column;height:100%;overflow:hidden;">
        <div class="sb-head">
          <div class="sb-head-top">
            <div class="sb-brand">🧩 模块化安装教程（v2.3）</div>
            <span id="step-counter" class="mono" style="font-size:12px;color:var(--muted);">1 / 15</span>
          </div>
          <div class="sb-progress-bar"><div id="sb-progress-fill" class="sb-progress-fill"></div></div>
        </div>
        <div class="sb-tabs cols-2" role="tablist">
          <button type="button" id="tab-detail" class="sb-tab" role="tab" aria-selected="true">本步拆解与物料</button>
          <button type="button" id="tab-tree" class="sb-tab" role="tab" aria-selected="false">全部 15 步模块目录</button>
        </div>
        <div id="pane-detail" class="sb-body">
          <div id="sb-repeat-badge" class="badge badge-repeat" style="align-self:flex-start;">×6 根同法操作</div>
          <div class="detail-box">
            <div class="row-between">
              <h3>严格小部件安装顺序（点击跳播该子序）</h3>
              <label style="display:inline-flex;align-items:center;gap:5px;font-size:11px;cursor:pointer;color:var(--muted);">
                <input id="chk-step-done" type="checkbox" style="accent-color:var(--success);" />
                <span>标记已装完</span>
              </label>
            </div>
            <ul id="seq-list" class="seq-list"></ul>
          </div>
          <div class="detail-box">
            <h3>本步所需物料清单</h3>
            <ul id="bom-list" class="bom-list"></ul>
          </div>
          <div id="tip-box" class="tip-box"></div>
        </div>
        <div id="pane-tree" class="sb-body hidden"></div>
      </div>

      <!-- SIDEBAR MODE 2: STEP 3D VIEWER -->
      <div id="sb-viewer" class="hidden" style="display:flex;flex-direction:column;height:100%;overflow:hidden;">
        <div class="sb-head">
          <div class="sb-head-top">
            <div class="sb-brand">🔍 STEP 3D 模型查看器（v2.3）</div>
            <span id="v-review-progress" class="mono" style="font-size:12px;color:var(--muted);">已确认 0/9</span>
          </div>
          <div class="sb-progress-bar"><div id="v-review-bar" class="sb-progress-fill" style="width:0%;"></div></div>
        </div>
        <div class="sb-tabs cols-4" role="tablist">
          <button type="button" data-vtab="issues" class="sb-tab vtab-btn" role="tab" aria-selected="true">验收清单</button>
          <button type="button" data-vtab="motion" class="sb-tab vtab-btn" role="tab" aria-selected="false">动作碰撞</button>
          <button type="button" data-vtab="inspect" class="sb-tab vtab-btn" role="tab" aria-selected="false">剖切爆炸</button>
          <button type="button" data-vtab="parts" class="sb-tab vtab-btn" role="tab" aria-selected="false">图层零件</button>
        </div>

        <!-- Viewer Tab 1: 9-Item Verification Checklist -->
        <div id="vpane-issues" class="sb-body vpane">
          <div class="grid-4">
            <button type="button" data-sev="all" class="v-btn primary sev-btn">全部 9</button>
            <button type="button" data-sev="P0" class="v-btn sev-btn">P0 · 4</button>
            <button type="button" data-sev="P1" class="v-btn sev-btn">P1 · 3</button>
            <button type="button" data-sev="P2" class="v-btn sev-btn">P2 · 2</button>
          </div>
          <div class="row-between" style="font-size:11.5px;color:var(--muted);">
            <button type="button" id="v-reset-overview" class="v-link">回到整机总览视角</button>
            <label style="display:inline-flex;align-items:center;gap:5px;cursor:pointer;">
              <input id="v-chk-auto-demo" type="checkbox" checked style="accent-color:var(--primary);" />
              <span>点选自动演示动作</span>
            </label>
          </div>
          <div id="v-issue-cards" style="display:flex;flex-direction:column;gap:8px;"></div>
        </div>

        <!-- Viewer Tab 2: Motion & Real-Time Collision -->
        <div id="vpane-motion" class="sb-body vpane hidden">
          <div class="detail-box">
            <div class="row-between">
              <h3>抽屉 / 杯篮联动拉出（0–350 mm）</h3>
              <div style="display:flex;gap:8px;">
                <button type="button" id="v-pull-all" class="v-link">全拉出</button>
                <button type="button" id="v-reset-pull" class="v-link">全归位</button>
              </div>
            </div>
            <div style="display:flex;gap:6px;">
              <button type="button" id="v-anim-play" class="v-btn primary" style="flex:1;">▶ 自动推拉检验</button>
              <button type="button" id="v-step-fwd" class="v-btn">+5mm</button>
              <button type="button" id="v-step-bwd" class="v-btn">-5mm</button>
            </div>
            <label class="v-chk-row">
              <span>遇动态碰撞自动刹停并聚焦</span>
              <input id="v-chk-stop-clash" type="checkbox" checked />
            </label>
            <div style="display:flex;flex-direction:column;gap:4px;">
              <div class="row-between"><span>下层亚克力抽屉 <span id="v-badge-lower" class="badge hidden" style="background:var(--danger);color:#fff;">撞</span></span><span id="v-val-lower" class="mono">0 mm</span></div>
              <input id="v-pull-lower" type="range" min="0" max="350" step="1" value="0" class="v-range" />
            </div>
            <div style="display:flex;flex-direction:column;gap:4px;">
              <div class="row-between"><span>中层亚克力抽屉 <span id="v-badge-middle" class="badge hidden" style="background:var(--danger);color:#fff;">撞</span></span><span id="v-val-middle" class="mono">0 mm</span></div>
              <input id="v-pull-middle" type="range" min="0" max="350" step="1" value="0" class="v-range" />
            </div>
            <div style="display:flex;flex-direction:column;gap:4px;">
              <div class="row-between"><span>上层 304 金属杯篮 <span id="v-badge-basket" class="badge hidden" style="background:var(--danger);color:#fff;">撞</span></span><span id="v-val-basket" class="mono">0 mm</span></div>
              <input id="v-pull-basket" type="range" min="0" max="350" step="1" value="0" class="v-range" />
            </div>
          </div>

          <div class="detail-box">
            <div class="row-between">
              <h3>实时碰撞检测报告</h3>
              <label style="display:inline-flex;align-items:center;gap:5px;font-size:11.5px;color:var(--muted);cursor:pointer;">
                <input id="v-chk-clash-box" type="checkbox" checked style="accent-color:var(--primary);" />
                <span>红框高亮</span>
              </label>
            </div>
            <div class="row-between" style="font-size:11.5px;color:var(--muted);">
              <span>动态运动碰撞（当前行程）</span><strong id="v-dyn-clash-cnt" class="mono">0</strong>
            </div>
            <div id="v-dyn-clash-list" style="display:flex;flex-direction:column;gap:5px;font-size:11.5px;"></div>
            <div class="row-between" style="font-size:11.5px;color:var(--muted);padding-top:6px;border-top:1px solid var(--border);">
              <span>全机静态穿模（结构与螺母）</span><strong id="v-sta-clash-cnt" class="mono">0</strong>
            </div>
            <div id="v-sta-clash-list" style="display:flex;flex-direction:column;gap:5px;font-size:11.5px;"></div>
          </div>
        </div>

        <!-- Viewer Tab 3: Exploded View & Live Section Clipping -->
        <div id="vpane-inspect" class="sb-body vpane hidden">
          <div class="detail-box">
            <div class="row-between">
              <h3>装配爆炸拆解</h3>
              <button type="button" id="v-reset-explode" class="v-link">合拢复位</button>
            </div>
            <div class="row-between" style="font-size:11.5px;color:var(--muted);">
              <span>拆解比例</span><span id="v-val-explode" class="mono">0%</span>
            </div>
            <input id="v-slider-explode" type="range" min="0" max="100" step="1" value="0" class="v-range" />
            <div class="grid-3">
              <button type="button" data-exp="0" class="v-btn exp-quick">0%</button>
              <button type="button" data-exp="45" class="v-btn exp-quick">45% 半拆</button>
              <button type="button" data-exp="100" class="v-btn exp-quick">100% 全拆</button>
            </div>
          </div>

          <div class="detail-box">
            <div class="row-between">
              <h3>实时剖切面（查看槽内连接）</h3>
              <button type="button" id="v-clip-off" class="v-link">关闭</button>
            </div>
            <div class="grid-4">
              <button type="button" data-clip="none" class="v-btn primary clip-axis-btn">关闭</button>
              <button type="button" data-clip="x" class="v-btn clip-axis-btn">X 左右</button>
              <button type="button" data-clip="y" class="v-btn clip-axis-btn">Y 前后</button>
              <button type="button" data-clip="z" class="v-btn clip-axis-btn">Z 上下</button>
            </div>
            <div id="v-clip-controls" class="disabled-area" style="display:flex;flex-direction:column;gap:6px;">
              <div class="row-between" style="font-size:11.5px;color:var(--muted);">
                <span>剖切坐标</span><span id="v-val-clip" class="mono">—</span>
              </div>
              <input id="v-slider-clip" type="range" min="0" max="1000" step="1" value="500" class="v-range" />
              <label class="v-chk-row">
                <span>反转保留方向</span>
                <input id="v-chk-clip-flip" type="checkbox" />
              </label>
            </div>
          </div>

          <div class="detail-box">
            <h3>着色与辅助显示</h3>
            <div class="grid-2">
              <button type="button" id="v-mode-audit" class="v-btn primary">验收高亮色标</button>
              <button type="button" id="v-mode-real" class="v-btn">真实材质原色</button>
            </div>
            <label class="v-chk-row">
              <span>自动透视遮挡邻件 (F07/F09)</span>
              <input id="v-chk-xray" type="checkbox" checked />
            </label>
            <label class="v-chk-row">
              <span>地面 100 mm 标尺网格</span>
              <input id="v-chk-grid" type="checkbox" checked />
            </label>
          </div>
        </div>

        <!-- Viewer Tab 4: Sub-Assembly Layers & Part Inspector -->
        <div id="vpane-parts" class="sb-body vpane hidden">
          <div class="detail-box">
            <div class="row-between">
              <h3>子装配图层开关</h3>
              <button type="button" id="v-all-layers" class="v-link">全部显示</button>
            </div>
            <div id="v-layer-list" class="grid-2"></div>
          </div>

          <div class="detail-box">
            <div class="row-between">
              <h3>选中零件操作与详情</h3>
              <button type="button" id="v-unhide-all" class="v-link">恢复隐藏 (<span id="v-hidden-cnt">0</span>)</button>
            </div>
            <div id="v-sel-actions" class="grid-3 disabled-area">
              <button type="button" id="v-hide-part" class="v-btn">隐藏此件</button>
              <button type="button" id="v-ghost-part" class="v-btn">半透明</button>
              <button type="button" id="v-isolate-part" class="v-btn">仅看此件</button>
            </div>
            <div id="v-sel-card" style="padding:8px 9px;border-radius:7px;background:var(--card);border:1px solid var(--border);font-size:11.5px;color:var(--muted);line-height:1.5;word-break:break-all;">
              尚未选中零件。点击 3D 模型任意构件查看 STEP 名称、实时坐标与尺寸，双击聚焦。
            </div>
          </div>
        </div>
      </div>
    </aside>
  </div>

  <script>
  const MESH_B64 = "__MESH_B64__";
  const STEPS = __STEPS_JSON__;
  const STEP_INDEX = Object.fromEntries(STEPS.map((s, idx) => [s.id, idx]));

  const LAYERS = [
    { id: 'frame',         label: '主框架与角码' },
    { id: 'wood',          label: '台面/层板/EVA' },
    { id: 'accessories',   label: '毛毡与薄J钩' },
    { id: 'pegboard',      label: '双片 4mm 洞洞板' },
    { id: 'hood',          label: '顶部悬挑灯框' },
    { id: 'basket',        label: '上层 304 杯篮' },
    { id: 'middle_drawer', label: '中层亚克力抽屉' },
    { id: 'lower_drawer',  label: '下层亚克力抽屉' },
    { id: 'rails',         label: '三层 350mm 滑轨' },
  ];

  const ISSUES = [
    {
      id: 1, sev: 'P0', sevLabel: '✓ P0 已修', color: '#16a34a',
      title: 'F08 改 3030 内置角槽件 · 下抽全拉 350 mm 零碰撞',
      short: '取消顶面凸出角码，下抽及滑轨中节净空 ≥15 mm',
      problem: '原设计：F08 顶面角码凸出至 Z=130，下抽拉出即与底框角码撞死。',
      fix: '已改为嘉立创原厂 TPEM-308-M6 浇铸 L 型内置角槽件（完全藏入槽内），实测 0–350 mm 全行程 0 碰撞。',
      anchor: [585, 15, 95], anchorMove: null,
      cam: { target: [540, 15, 138], yaw: -0.46, pitch: 0.16, dist: 580 },
      pull: { lower: 160, middle: 0, basket: 0 }, explode: 0, xray: false, visible: null,
      actionLabel: '▶ 0→350 mm 推拉验收',
      runAction: () => {
        vState.stopOnClash = true;
        document.getElementById('v-chk-stop-clash').checked = true;
        vState.animPhase = 0; vState.animDir = 1;
        for (const k of ['lower', 'middle', 'basket']) setViewerPull(k, 0);
        vState.animPlaying = true; syncViewerPlayBtn();
      },
    },
    {
      id: 2, sev: 'P0', sevLabel: '✓ P0 已修', color: '#16a34a',
      title: '取消穿模非标板 P06 · F12/F13 全换内置角槽件',
      short: '消除与左仓横梁 F07/F09 重叠，底梁抬升至 Z80 顶面全平',
      problem: '原设计：底侧平接板 P06 埋穿左仓横梁 F07/F09 造成静态穿模。',
      fix: '取消 4 片非标 P06，F12/F13 两端全部改用 TPEM-308-M6 内置角槽件，且底梁抬至 Z80 使顶面 Z110 齐平。',
      anchor: [465, 32, 95], anchorMove: null,
      cam: { target: [465, 32, 95], yaw: -0.78, pitch: 0.26, dist: 340 },
      pull: { lower: 0, middle: 0, basket: 0 }, explode: 0, xray: true,
      visible: { frame: true, wood: false, accessories: false, pegboard: true, hood: true, basket: true, middle_drawer: true, lower_drawer: true, rails: true },
      actionLabel: '切 Y 剖面看槽内隐藏件',
      runAction: () => {
        setClipAxis('y'); vState.clipPos = 22;
        document.getElementById('v-slider-clip').value = 22;
        document.getElementById('v-val-clip').textContent = 'Y = 22 mm';
        needsRender = true;
      },
    },
    {
      id: 3, sev: 'P0', sevLabel: '✓ P0 已修', color: '#16a34a',
      title: '4 mm 洞洞板扩宽 510 mm 直锁立柱前槽 · 取消 F30',
      short: '取消 P02 与下背梁 F30，降本并实现 5 层叠片零干涉',
      problem: '原设计：490 mm 洞洞板靠 P02 偏置，背面螺母切入后立柱并撞击横梁。',
      fix: '降厚至 4 mm 扩宽至 510×274，8 处直对 F04/F06 前槽（Ø12×20 隔柱 + Ø15 大垫片 + EDLG-S1-M5-L30），砍掉冗余 F30。',
      anchor: [465, 400, 1413], anchorMove: null,
      cam: { target: [705, 405, 1180], yaw: -0.45, pitch: 0.14, dist: 720 },
      pull: { lower: 0, middle: 0, basket: 0 }, explode: 0, xray: false, visible: null,
    },
    {
      id: 4, sev: 'P0', sevLabel: '✓ P0 已修', color: '#16a34a',
      title: 'LED 铝槽内移避让 · 与 4 颗 TPEZ-308-G 零干涉',
      short: '左右 140 mm 铝槽距灯罩托块横向净空 ≥3 mm',
      problem: '原设计：灯罩托夹内腿与左右 LED 铝槽发生 4 处 1 mm 实体重叠。',
      fix: '左右铝槽内移至 X=503..516 / 894..907，配原厂 TPEZ-308-G 托块与 3 mm 乳白 PMMA 扩散板，0 干涉。',
      anchor: [490, 290, 1448], anchorMove: null,
      cam: { target: [495, 330, 1450], yaw: -0.82, pitch: -0.25, dist: 340 },
      pull: { lower: 0, middle: 0, basket: 0 }, explode: 0, xray: false,
      visible: { frame: true, wood: false, accessories: false, pegboard: false, hood: true, basket: false, middle_drawer: false, lower_drawer: false, rails: false },
    },
    {
      id: 5, sev: 'P1', sevLabel: '✓ P1 已修', color: '#0284c7',
      title: '抽屉侧梁拉通 330 mm + 后下角内置 TPDG-206-D5',
      short: '滑轨 3 孔全落槽，精简 4 套冗余 TPDB，底板零豁口',
      problem: '原设计：310 mm 下侧梁尾孔落空，后下角外露角码与抽屉底板冲突。',
      fix: '上下侧梁拉通至 330 mm，后下角用 TPDG-206-D5 内置角槽件锁死并砍掉 4 套冗余后下 TPDB（整机角码精简至 52 套）。',
      anchor: [503, 370, 145], anchorMove: 'lower',
      cam: { target: [700, 230, 195], yaw: -2.42, pitch: 0.38, dist: 720 },
      pull: { lower: 0, middle: 0, basket: 0 }, explode: 0, xray: false,
      visible: { frame: false, wood: false, accessories: false, pegboard: false, hood: false, basket: false, middle_drawer: false, lower_drawer: true, rails: true },
    },
    {
      id: 6, sev: 'P1', sevLabel: '✓ P1 已修', color: '#0284c7',
      title: '三层统一嘉立创 DHJY-D-L350 + 弹珠螺母 + 超薄 M4',
      short: '弃用弹片螺母改弹珠螺母，EDDM 超薄头绝不刮滑轨',
      problem: '嘉立创凹槽对弹片螺母兼容差；普通螺钉头过厚易刮擦滑轨中节。',
      fix: '统一 DHJY-D-L350，外轨配 TPAJ-N-8-M4 + EDDM-M4-L8，抽屉内轨配 TPAB-N-6-M4 + EDDM-M4-L6（绝不顶底）。',
      anchor: [486, 205, 355], anchorMove: 'middle',
      cam: { target: [505, 130, 360], yaw: -0.95, pitch: 0.16, dist: 560 },
      pull: { lower: 0, middle: 140, basket: 0 }, explode: 0, xray: false, visible: null,
    },
    {
      id: 7, sev: 'P1', sevLabel: '✓ P1 已修', color: '#0284c7',
      title: '顶灯框改 TPER-308-T/B 端面件 · 后高柱降高至 1390 mm',
      short: '全封闭三通/两通替代非标 P03/P04，总高 1465 mm',
      problem: '原设计悬挑灯框靠外露非标板 P03/P04 勉强拉结且后柱冗余偏高。',
      fix: '后立柱 F04/F06 切 1390 mm 双端攻 M8，灯臂 170 mm，后装 TPER-308-T 三通、前装 TPER-308-B 两通，全封闭零非标板。',
      anchor: [465, 435, 1450], anchorMove: null,
      cam: { target: [690, 320, 1435], yaw: -0.88, pitch: 0.24, dist: 680 },
      pull: { lower: 0, middle: 0, basket: 0 }, explode: 0, xray: false, visible: null,
    },
    {
      id: 8, sev: 'P2', sevLabel: '✓ P2 已修', color: '#7c3aed',
      title: '抽屉 Z6 标准沉孔隐藏 M6×25 + 嘉立创 TPNT-T 长虹亚克力',
      short: 'xc.jlcfa.com 自动报价 0 非标孔，纯矩形长虹免切角',
      problem: '原沉孔深 6.0 mm 触发非标询价；带缺口长虹亚克力嘉立创不支持切角。',
      fix: '改用官方欧标 2020 Z6 孔（Ø6.5/Ø11×6.5）配 M6×25；前面板改纯矩形 383×160×5 上下入槽 + 4 颗 TPDQ-206-D-20 托块。',
      anchor: [503, 50, 455], anchorMove: 'middle',
      cam: { target: [540, 20, 415], yaw: -0.75, pitch: 0.22, dist: 560 },
      pull: { lower: 0, middle: 120, basket: 0 }, explode: 0, xray: false, visible: null,
    },
    {
      id: 9, sev: 'P2', sevLabel: '✓ P2 已修', color: '#7c3aed',
      title: '台面改 6 件薄不锈钢 L 片锁底 + 左仓双层板 1 mm EVA',
      short: '省去 14 套厚重板材角码，两块 E0 层板与抽屉底板统一为 12 mm（416×426×12）',
      problem: '原方案台面及左仓层板共用 14 套铸铝角码，成本偏高且拆装不便。',
      fix: '18 mm 海洋板台面改 6 件 20×20×2 薄 L 片锁底（M5×8 + ST4.8×13）；左仓两块同尺寸 E0 层板直落 4 条 1 mm EVA 防滑条。',
      anchor: [405, 420, 822], anchorMove: null,
      cam: { target: [340, 220, 680], yaw: -0.58, pitch: -0.15, dist: 1120 },
      pull: { lower: 0, middle: 0, basket: 0 }, explode: 0.32, xray: false, visible: null,
    },
  ];

  const BASE_MATS = {
    aluminum:      { c: [0.75, 0.79, 0.82], a: 1.0, spec: 0.55, shin: 36 },
    hardware:      { c: [0.50, 0.56, 0.61], a: 1.0, spec: 0.60, shin: 42 },
    wood:          { c: [0.77, 0.58, 0.38], a: 1.0, spec: 0.14, shin: 12 },
    acrylic:       { c: [0.58, 0.86, 0.90], a: 0.44, spec: 0.72, shin: 64 },
    steel:         { c: [0.64, 0.69, 0.73], a: 1.0, spec: 0.68, shin: 50 },
    rubber:        { c: [0.18, 0.21, 0.23], a: 1.0, spec: 0.12, shin: 10 },
    rail:          { c: [0.30, 0.38, 0.44], a: 1.0, spec: 0.62, shin: 42 },
    darksteel:     { c: [0.28, 0.34, 0.38], a: 1.0, spec: 0.55, shin: 38 },
    felt:          { c: [0.27, 0.29, 0.32], a: 1.0, spec: 0.06, shin: 8 },
    lamp_diffuser: { c: [0.95, 0.94, 0.89], a: 0.90, spec: 0.20, shin: 16 },
    lamp_lens:     { c: [1.00, 0.89, 0.64], a: 1.0, spec: 0.20, shin: 12, em: 0.45 },
  };
  const ROLE_ACTIVE_MATS = {
    washer:    { c: [0.05, 0.82, 0.92], a: 1.0, spec: 0.70, shin: 52, em: 0.32 },
    spacer:    { c: [0.05, 0.82, 0.92], a: 1.0, spec: 0.65, shin: 48, em: 0.28 },
    nut:       { c: [0.72, 0.35, 0.98], a: 1.0, spec: 0.65, shin: 48, em: 0.30 },
    hidden:    { c: [0.72, 0.35, 0.98], a: 1.0, spec: 0.65, shin: 48, em: 0.30 },
    eva:       { c: [0.16, 0.84, 0.42], a: 1.0, spec: 0.25, shin: 16, em: 0.34 },
    screw:     { c: [0.98, 0.64, 0.08], a: 1.0, spec: 0.70, shin: 52, em: 0.30 },
    angle:     { c: [0.98, 0.64, 0.08], a: 1.0, spec: 0.60, shin: 42, em: 0.24 },
    clip:      { c: [0.98, 0.64, 0.08], a: 1.0, spec: 0.65, shin: 46, em: 0.26 },
    connector: { c: [0.98, 0.64, 0.08], a: 1.0, spec: 0.65, shin: 46, em: 0.26 },
    cap:       { c: [0.98, 0.82, 0.20], a: 1.0, spec: 0.50, shin: 36, em: 0.26 },
    foot:      { c: [0.98, 0.64, 0.08], a: 1.0, spec: 0.35, shin: 24, em: 0.22 },
    rail:      { c: [0.98, 0.64, 0.08], a: 1.0, spec: 0.62, shin: 44, em: 0.22 },
    panel:     { c: [0.98, 0.72, 0.24], a: 0.86, spec: 0.45, shin: 32, em: 0.20 },
    profile:   { c: [0.96, 0.76, 0.30], a: 1.0, spec: 0.58, shin: 40, em: 0.18 },
  };
  const HL_MATS = {
    clash:    { c: [0.96, 0.10, 0.24], a: 1.0, spec: 0.50, shin: 32, em: 0.28 },
    orange:   { c: [0.95, 0.44, 0.04], a: 1.0, spec: 0.35, shin: 24, em: 0.16 },
    blue:     { c: [0.08, 0.42, 0.88], a: 1.0, spec: 0.45, shin: 32, em: 0.14 },
    green:    { c: [0.08, 0.64, 0.28], a: 1.0, spec: 0.40, shin: 28, em: 0.14 },
    selected: { c: [0.98, 0.82, 0.10], a: 1.0, spec: 0.50, shin: 36, em: 0.26 },
    measureA: { c: [0.06, 0.78, 0.86], a: 1.0, spec: 0.50, shin: 36, em: 0.24 },
    measureB: { c: [0.76, 0.22, 0.92], a: 1.0, spec: 0.50, shin: 36, em: 0.24 },
    ghost:    { c: [0.70, 0.76, 0.84], a: 0.16, spec: 0.25, shin: 16 },
    xray:     { c: [0.74, 0.79, 0.84], a: 0.22, spec: 0.30, shin: 20 },
  };

  const CLIP_RANGES = { x: [-20, 1020, 480], y: [-350, 480, 120], z: [0, 1520, 820] };

  // --- Unified App State (Independent Per-Mode States + Shared Camera) ---
  const app = {
    mode: 'tutorial', // 'tutorial' | 'viewer'
    cam: { target: [480, 225, 420], yaw: -0.62, pitch: 0.24, dist: 2150, goal: null },
    savedCam: {
      tutorial: { target: [480, 225, 420], yaw: -0.62, pitch: 0.24, dist: 2150 },
      viewer:   { target: [485, 225, 740], yaw: -0.62, pitch: 0.28, dist: 2480 },
    },
  };

  const tState = {
    stepIdx: 0,
    progress: 0,
    playing: true,
    speed: 1.0,
    macroCam: false,
    showGhostCtx: false,
    showTrails: true,
    showCallouts: true,
    xrayProfiles: false,
    completedSteps: new Set(),
    selectedPart: -1,
    pull: { lower: 0, middle: 0, basket: 0 },
  };

  const vState = {
    tool: 'orbit', // 'orbit' | 'pull' | 'measure'
    auditMode: true,
    xray: true,
    showGrid: true,
    showPins: true,
    showClashBoxes: true,
    stopOnClash: true,
    autoDemoOnIssue: true,
    activeIssueId: null,
    sevFilter: 'all',
    checkedIssues: new Set(),
    pull: { lower: 0, middle: 0, basket: 0 },
    explode: 0,
    clipAxis: 'none',
    clipPos: 500,
    clipFlip: false,
    visible: Object.fromEntries(LAYERS.map(l => [l.id, true])),
    hiddenParts: new Set(),
    ghostParts: new Set(),
    selectedIdx: -1,
    measureA: -1,
    measureB: -1,
    animPlaying: false,
    animDir: 1,
    animPhase: 0,
    dynamicClashes: [],
    staticClashes: [],
    clashingIdxSet: new Set(),
  };

  // --- Accessible Toolbar Roving Tabindex Fallback (modern-web-guidance: toolbar) ---
  (function initToolbar() {
    const bar = document.querySelector('[role="toolbar"]');
    if (!('focusGroup' in HTMLElement.prototype)) {
      const visibleItems = () => Array.from(bar.querySelectorAll('button')).filter(b => b.offsetParent !== null);
      const syncTab = active => {
        const list = visibleItems();
        list.forEach((b, i) => (b.tabIndex = (active ? b === active : i === 0) ? 0 : -1));
      };
      syncTab(null);
      bar.addEventListener('focusin', ({ target }) => {
        if (target.tagName === 'BUTTON') syncTab(target);
      });
      bar.addEventListener('keydown', e => {
        const list = visibleItems();
        const idx = list.indexOf(document.activeElement);
        if (idx < 0) return;
        const rtl = getComputedStyle(bar).direction === 'rtl';
        let next = -1;
        if (e.key === 'ArrowRight') next = (idx + (rtl ? -1 : 1) + list.length) % list.length;
        else if (e.key === 'ArrowLeft') next = (idx + (rtl ? 1 : -1) + list.length) % list.length;
        else if (e.key === 'Home') next = 0;
        else if (e.key === 'End') next = list.length - 1;
        if (next >= 0) { e.preventDefault(); list[next].focus(); }
      });
    }
  })();

  function announce(msg) {
    const el = document.getElementById('tb-status');
    if (el) el.textContent = msg;
  }

  // --- Matrix & Math ---
  function mat4Perspective(fovy, aspect, near, far) {
    const f = 1 / Math.tan(fovy / 2), nf = 1 / (near - far);
    return new Float32Array([
      f / aspect, 0, 0, 0,
      0, f, 0, 0,
      0, 0, (far + near) * nf, -1,
      0, 0, 2 * far * near * nf, 0,
    ]);
  }
  function mat4LookAt(eye, center, up) {
    let zx = eye[0] - center[0], zy = eye[1] - center[1], zz = eye[2] - center[2];
    let len = Math.hypot(zx, zy, zz) || 1; zx /= len; zy /= len; zz /= len;
    let xx = up[1]*zz - up[2]*zy, xy = up[2]*zx - up[0]*zz, xz = up[0]*zy - up[1]*zx;
    len = Math.hypot(xx, xy, xz) || 1; xx /= len; xy /= len; xz /= len;
    let yx = zy*xz - zz*xy, yy = zz*xx - zx*xz, yz = zx*xy - zy*xx;
    return new Float32Array([
      xx, yx, zx, 0,
      xy, yy, zy, 0,
      xz, yz, zz, 0,
      -(xx*eye[0] + xy*eye[1] + xz*eye[2]),
      -(yx*eye[0] + yy*eye[1] + yz*eye[2]),
      -(zx*eye[0] + zy*eye[1] + zz*eye[2]),
      1,
    ]);
  }
  function mat4Mul(a, b) {
    const out = new Float32Array(16);
    for (let c = 0; c < 4; c++)
      for (let r = 0; r < 4; r++)
        out[c*4 + r] = a[r]*b[c*4] + a[4+r]*b[c*4+1] + a[8+r]*b[c*4+2] + a[12+r]*b[c*4+3];
    return out;
  }
  function projectPoint(vp, p, cssW, cssH) {
    const x = vp[0]*p[0] + vp[4]*p[1] + vp[8]*p[2] + vp[12];
    const y = vp[1]*p[0] + vp[5]*p[1] + vp[9]*p[2] + vp[13];
    const z = vp[2]*p[0] + vp[6]*p[1] + vp[10]*p[2] + vp[14];
    const w = vp[3]*p[0] + vp[7]*p[1] + vp[11]*p[2] + vp[15];
    if (w <= 0.001) return null;
    const ndcX = x / w, ndcY = y / w, ndcZ = z / w;
    if (ndcZ < -1 || ndcZ > 1) return null;
    return {
      sx: (ndcX * 0.5 + 0.5) * cssW,
      sy: (0.5 - ndcY * 0.5) * cssH,
      visible: ndcX >= -1.05 && ndcX <= 1.05 && ndcY >= -1.05 && ndcY <= 1.05,
    };
  }
  function easeOutCubic(u) { return 1 - Math.pow(1 - u, 3); }
  function clamp01(u) { return u < 0 ? 0 : (u > 1 ? 1 : u); }

  async function decodeBundle(b64) {
    const binStr = atob(b64);
    const bytes = new Uint8Array(binStr.length);
    for (let i = 0; i < binStr.length; i++) bytes[i] = binStr.charCodeAt(i);
    const ds = new DecompressionStream('gzip');
    const stream = new Blob([bytes]).stream().pipeThrough(ds);
    const buf = await new Response(stream).arrayBuffer();
    const dv = new DataView(buf);
    const metaLen = dv.getUint32(0, true);
    const pad = dv.getUint32(4, true);
    const meta = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, metaLen)));
    return { meta, buf, binBase: 8 + metaLen + pad };
  }

  // --- Shared WebGL2 Setup (with uClip for live section planes in Viewer Mode) ---
  const canvas = document.getElementById('glcanvas');
  const gl = canvas.getContext('webgl2', { antialias: true, alpha: false, preserveDrawingBuffer: false });
  if (!gl) {
    document.getElementById('load-status').textContent = '浏览器不支持 WebGL2，请使用新版 Chrome / Safari / Edge 打开。';
    throw new Error('No WebGL2');
  }
  function compileShader(type, src) {
    const s = gl.createShader(type);
    gl.shaderSource(s, src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
    return s;
  }
  function linkProgram(vs, fs) {
    const p = gl.createProgram();
    gl.attachShader(p, compileShader(gl.VERTEX_SHADER, vs));
    gl.attachShader(p, compileShader(gl.FRAGMENT_SHADER, fs));
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    return p;
  }

  const mainProg = linkProgram(`#version 300 es
    layout(location = 0) in vec3 aPos;
    uniform mat4 uVP;
    uniform vec3 uOffset;
    out vec3 vWorld;
    void main() {
      vec3 p = aPos * 0.1 + uOffset;
      vWorld = p;
      gl_Position = uVP * vec4(p, 1.0);
    }
  `, `#version 300 es
    precision highp float;
    in vec3 vWorld;
    uniform vec3 uEye;
    uniform vec3 uColor;
    uniform float uAlpha;
    uniform float uSpec;
    uniform float uShin;
    uniform float uEmit;
    uniform vec4 uClip;
    out vec4 fragColor;
    void main() {
      if (dot(uClip.xyz, uClip.xyz) > 0.5 && dot(vWorld, uClip.xyz) > uClip.w) discard;
      vec3 dx = dFdx(vWorld);
      vec3 dy = dFdy(vWorld);
      vec3 N = normalize(cross(dx, dy));
      if (!gl_FrontFacing) N = -N;
      vec3 V = normalize(uEye - vWorld);

      vec3 L1 = normalize(vec3(-0.55, -0.75, 0.85));
      vec3 L2 = normalize(vec3(0.75, -0.35, 0.45));
      vec3 L3 = normalize(vec3(0.25, 0.85, 0.55));
      float d1 = max(dot(N, L1), 0.0);
      float d2 = max(dot(N, L2), 0.0);
      float d3 = max(dot(N, L3), 0.0);
      float hemi = 0.5 + 0.5 * N.z;
      vec3 H1 = normalize(L1 + V);
      vec3 H2 = normalize(L2 + V);
      float s1 = pow(max(dot(N, H1), 0.0), uShin) * uSpec;
      float s2 = pow(max(dot(N, H2), 0.0), uShin) * uSpec * 0.45;
      vec3 ambient = mix(vec3(0.25, 0.27, 0.31), vec3(0.44, 0.46, 0.50), hemi);
      vec3 lit = uColor * (ambient + d1 * 0.62 + d2 * 0.30 + d3 * 0.28 + uEmit) + vec3(s1 + s2);
      lit = pow(clamp(lit, 0.0, 1.0), vec3(0.95));
      fragColor = vec4(lit, uAlpha);
    }
  `);

  const pickProg = linkProgram(`#version 300 es
    layout(location = 0) in vec3 aPos;
    uniform mat4 uVP;
    uniform vec3 uOffset;
    out vec3 vWorld;
    void main() {
      vec3 p = aPos * 0.1 + uOffset;
      vWorld = p;
      gl_Position = uVP * vec4(p, 1.0);
    }
  `, `#version 300 es
    precision highp float;
    in vec3 vWorld;
    uniform vec3 uIdColor;
    uniform vec4 uClip;
    out vec4 fragColor;
    void main() {
      if (dot(uClip.xyz, uClip.xyz) > 0.5 && dot(vWorld, uClip.xyz) > uClip.w) discard;
      fragColor = vec4(uIdColor, 1.0);
    }
  `);

  const lineProg = linkProgram(`#version 300 es
    layout(location = 0) in vec3 aPos;
    uniform mat4 uVP;
    void main() { gl_Position = uVP * vec4(aPos, 1.0); }
  `, `#version 300 es
    precision highp float;
    uniform vec4 uColor;
    out vec4 fragColor;
    void main() { fragColor = uColor; }
  `);

  const locMain = {
    aPos: gl.getAttribLocation(mainProg, 'aPos'),
    uVP: gl.getUniformLocation(mainProg, 'uVP'),
    uOffset: gl.getUniformLocation(mainProg, 'uOffset'),
    uEye: gl.getUniformLocation(mainProg, 'uEye'),
    uColor: gl.getUniformLocation(mainProg, 'uColor'),
    uAlpha: gl.getUniformLocation(mainProg, 'uAlpha'),
    uSpec: gl.getUniformLocation(mainProg, 'uSpec'),
    uShin: gl.getUniformLocation(mainProg, 'uShin'),
    uEmit: gl.getUniformLocation(mainProg, 'uEmit'),
    uClip: gl.getUniformLocation(mainProg, 'uClip'),
  };
  const locPick = {
    aPos: gl.getAttribLocation(pickProg, 'aPos'),
    uVP: gl.getUniformLocation(pickProg, 'uVP'),
    uOffset: gl.getUniformLocation(pickProg, 'uOffset'),
    uIdColor: gl.getUniformLocation(pickProg, 'uIdColor'),
    uClip: gl.getUniformLocation(pickProg, 'uClip'),
  };
  const locLine = {
    aPos: gl.getAttribLocation(lineProg, 'aPos'),
    uVP: gl.getUniformLocation(lineProg, 'uVP'),
    uColor: gl.getUniformLocation(lineProg, 'uColor'),
  };

  // Floor Grid Buffer
  const gridLines = [];
  for (let x = -400; x <= 1400; x += 100) gridLines.push(x, -600, 0, x, 1000, 0);
  for (let y = -600; y <= 1000; y += 100) gridLines.push(-400, y, 0, 1400, y, 0);
  const gridVao = gl.createVertexArray();
  gl.bindVertexArray(gridVao);
  const gridBuf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, gridBuf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(gridLines), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(locLine.aPos);
  gl.vertexAttribPointer(locLine.aPos, 3, gl.FLOAT, false, 0, 0);
  gl.bindVertexArray(null);

  const dynLineVao = gl.createVertexArray();
  gl.bindVertexArray(dynLineVao);
  const dynLineBuf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, dynLineBuf);
  gl.enableVertexAttribArray(locLine.aPos);
  gl.vertexAttribPointer(locLine.aPos, 3, gl.FLOAT, false, 0, 0);
  gl.bindVertexArray(null);

  function pushBoxEdges(arr, b) {
    const [x0,y0,z0,x1,y1,z1] = b;
    const e = [
      [x0,y0,z0, x1,y0,z0], [x1,y0,z0, x1,y1,z0], [x1,y1,z0, x0,y1,z0], [x0,y1,z0, x0,y0,z0],
      [x0,y0,z1, x1,y0,z1], [x1,y0,z1, x1,y1,z1], [x1,y1,z1, x0,y1,z1], [x0,y1,z1, x0,y0,z1],
      [x0,y0,z0, x0,y0,z1], [x1,y0,z0, x1,y0,z1], [x1,y1,z0, x1,y1,z1], [x0,y1,z0, x0,y1,z1],
    ];
    for (const seg of e) arr.push(...seg);
  }
  function drawLineBatch(vp, verts, rgba, depthTest = true) {
    if (!verts.length) return;
    if (!depthTest) gl.disable(gl.DEPTH_TEST);
    gl.useProgram(lineProg);
    gl.uniformMatrix4fv(locLine.uVP, false, vp);
    gl.uniform4f(locLine.uColor, rgba[0], rgba[1], rgba[2], rgba[3]);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    gl.bindVertexArray(dynLineVao);
    gl.bindBuffer(gl.ARRAY_BUFFER, dynLineBuf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(verts), gl.DYNAMIC_DRAW);
    gl.drawArrays(gl.LINES, 0, verts.length / 3);
    gl.bindVertexArray(null);
    gl.disable(gl.BLEND);
    if (!depthTest) gl.enable(gl.DEPTH_TEST);
  }

  // Pick FBO
  const pickFbo = gl.createFramebuffer();
  const pickTex = gl.createTexture();
  const pickDepth = gl.createRenderbuffer();
  let pickW = 1, pickH = 1;
  function resizePick(w, h) {
    if (pickW === w && pickH === h) return;
    pickW = w; pickH = h;
    gl.bindTexture(gl.TEXTURE_2D, pickTex);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
    gl.bindRenderbuffer(gl.RENDERBUFFER, pickDepth);
    gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT16, w, h);
    gl.bindFramebuffer(gl.FRAMEBUFFER, pickFbo);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, pickTex, 0);
    gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, pickDepth);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  }

  let parts = [];
  let clearBg = [0.09, 0.11, 0.14];
  let needsRender = true;
  let lastVP = null;

  function syncTheme() {
    const isLight = document.documentElement.classList.contains('light') ||
      (!document.documentElement.classList.contains('dark') && window.matchMedia('(prefers-color-scheme: light)').matches);
    clearBg = isLight ? [0.91, 0.93, 0.96] : [0.09, 0.11, 0.14];
    needsRender = true;
  }

  // --- Shared Camera Helpers ---
  function getEye() {
    const c = app.cam;
    const cp = Math.cos(c.pitch);
    return [
      c.target[0] + c.dist * cp * Math.sin(c.yaw),
      c.target[1] - c.dist * cp * Math.cos(c.yaw),
      c.target[2] + c.dist * Math.sin(c.pitch),
    ];
  }
  function flyTo(cam) {
    app.cam.goal = { target: cam.target.slice(), yaw: cam.yaw, pitch: cam.pitch, dist: cam.dist };
    needsRender = true;
  }

  // ==================== PRIMARY MODE SWITCHER ====================
  function setAppMode(mode) {
    if (app.mode === mode) return;
    // Save current mode camera
    app.savedCam[app.mode] = {
      target: app.cam.target.slice(), yaw: app.cam.yaw, pitch: app.cam.pitch, dist: app.cam.dist,
    };
    app.mode = mode;
    const isTut = mode === 'tutorial';

    document.getElementById('mode-tutorial').setAttribute('aria-pressed', String(isTut));
    document.getElementById('mode-viewer').setAttribute('aria-pressed', String(!isTut));

    document.getElementById('tb-tutorial').classList.toggle('hidden', !isTut);
    document.getElementById('tb-viewer').classList.toggle('hidden', isTut);
    document.getElementById('tut-overlays').classList.toggle('hidden', !isTut);
    document.getElementById('viewer-overlays').classList.toggle('hidden', isTut);
    document.getElementById('sb-tutorial').classList.toggle('hidden', !isTut);
    document.getElementById('sb-viewer').classList.toggle('hidden', isTut);
    document.getElementById('callouts-layer').classList.toggle('hidden', !isTut);
    document.getElementById('pins-layer').classList.toggle('hidden', isTut || !vState.showPins);

    if (isTut) {
      vState.animPlaying = false; syncViewerPlayBtn();
      canvas.classList.remove('drag-drawer', 'measure-mode');
    } else {
      tState.playing = false; syncPlayButton();
      setViewerTool(vState.tool);
    }

    flyTo(app.savedCam[mode]);
    needsRender = true;
    announce(isTut ? '已切换到 3D 模块化安装教程' : '已切换到 STEP 3D 模型查看器');
  }
  document.getElementById('mode-tutorial').addEventListener('click', () => setAppMode('tutorial'));
  document.getElementById('mode-viewer').addEventListener('click', () => setAppMode('viewer'));

  // ==================== TUTORIAL LOGIC ====================
  function evalTutorialPart(p) {
    const step = STEPS[tState.stepIdx];
    const curStepIdx = tState.stepIdx;
    const pStepIdx = STEP_INDEX[p.step];
    const nPhases = step.phases.length;
    const phaseFloat = tState.progress * nPhases;
    const activePhase = Math.min(nPhases - 1, Math.floor(phaseFloat));

    let pullOff = [0, 0, 0];
    if (step.id === 'I7' && p.move) {
      if (p.move === 'lower' || p.move === 'lower_3') pullOff = [0, -tState.pull.lower, 0];
      else if (p.move === 'lower_2') pullOff = [0, -tState.pull.lower * 0.5, 0];
      else if (p.move === 'middle' || p.move === 'middle_3') pullOff = [0, -tState.pull.middle, 0];
      else if (p.move === 'middle_2') pullOff = [0, -tState.pull.middle * 0.5, 0];
      else if (p.move === 'basket' || p.move === 'basket_3') pullOff = [0, -tState.pull.basket, 0];
      else if (p.move === 'basket_2') pullOff = [0, -tState.pull.basket * 0.5, 0];
    }

    if (step.mode === 'bench') {
      const inModule = step.showModules.includes(p.module);
      if (!inModule) {
        if (tState.showGhostCtx) return { visible: true, ghost: true, active: false, moving: false, off: [0,0,0], trail: null };
        return { visible: false };
      }
      if (pStepIdx > curStepIdx) return { visible: false };
      if (pStepIdx < curStepIdx) return { visible: true, ghost: false, active: false, moving: false, off: [0,0,0], trail: null };
      if (p.phase > activePhase) return { visible: false };
      if (p.phase < activePhase) return { visible: true, ghost: false, active: false, moving: false, off: [0,0,0], trail: null };
      const rem = 1 - easeOutCubic(clamp01(phaseFloat - p.phase));
      const off = [p.vec[0]*rem, p.vec[1]*rem, p.vec[2]*rem];
      const moving = rem > 0.015;
      return {
        visible: true, ghost: false, active: true, moving, off,
        trail: moving ? [p.center[0]+off[0], p.center[1]+off[1], p.center[2]+off[2], p.center[0], p.center[1], p.center[2]] : null,
      };
    }

    const intSpec = step.integrateModules && step.integrateModules[p.module];
    if (intSpec && pStepIdx < curStepIdx) {
      if (intSpec.phase > activePhase) return { visible: false };
      if (intSpec.phase < activePhase) return { visible: true, ghost: false, active: false, moving: false, off: pullOff, trail: null };
      const rem = 1 - easeOutCubic(clamp01(phaseFloat - intSpec.phase));
      const off = [intSpec.vec[0]*rem + pullOff[0], intSpec.vec[1]*rem + pullOff[1], intSpec.vec[2]*rem + pullOff[2]];
      const moving = rem > 0.015;
      return { visible: true, ghost: false, active: moving, moving, off, trail: null };
    }

    const modIntIdx = {
      side_left: STEP_INDEX['I1'], side_mid: STEP_INDEX['I1'], side_right: STEP_INDEX['I1'],
      drawer_lower: STEP_INDEX['I6b'], drawer_middle: STEP_INDEX['I6b'], hood: STEP_INDEX['I7'],
    }[p.module];
    if (modIntIdx !== undefined && curStepIdx < modIntIdx) return { visible: false };

    if (pStepIdx > curStepIdx) return { visible: false };
    if (pStepIdx < curStepIdx) return { visible: true, ghost: false, active: false, moving: false, off: pullOff, trail: null };
    if (p.phase > activePhase) return { visible: false };
    if (p.phase < activePhase) return { visible: true, ghost: false, active: false, moving: false, off: pullOff, trail: null };
    const rem = 1 - easeOutCubic(clamp01(phaseFloat - p.phase));
    const off = [p.vec[0]*rem + pullOff[0], p.vec[1]*rem + pullOff[1], p.vec[2]*rem + pullOff[2]];
    const moving = rem > 0.015;
    return {
      visible: true, ghost: false, active: true, moving, off,
      trail: moving ? [p.center[0]+off[0], p.center[1]+off[1], p.center[2]+off[2], p.center[0], p.center[1], p.center[2]] : null,
    };
  }

  function resolveTutorialMat(p, st, idx) {
    if (idx === tState.selectedPart) return HL_MATS.selected;
    if (st.ghost) return HL_MATS.ghost;
    if (st.active) return ROLE_ACTIVE_MATS[p.role] || ROLE_ACTIVE_MATS.screw;
    if (tState.xrayProfiles && (p.role === 'profile' || p.role === 'panel')) return HL_MATS.xray;
    return BASE_MATS[p.mat] || BASE_MATS.hardware;
  }

  // ==================== STEP 3D VIEWER LOGIC ====================
  function getViewerKinematicOffset(p) {
    if (!p.vMove) return [0, 0, 0];
    if (p.vMove === 'lower') return [0, -vState.pull.lower, 0];
    if (p.vMove === 'lower_mid') return [0, -vState.pull.lower * 0.5, 0];
    if (p.vMove === 'middle') return [0, -vState.pull.middle, 0];
    if (p.vMove === 'middle_mid') return [0, -vState.pull.middle * 0.5, 0];
    if (p.vMove === 'basket') return [0, -vState.pull.basket, 0];
    if (p.vMove === 'basket_mid') return [0, -vState.pull.basket * 0.5, 0];
    return [0, 0, 0];
  }
  function getViewerExplodeOffset(p) {
    const t = vState.explode;
    if (t <= 0.001) return [0, 0, 0];
    const n = p.name.toLowerCase();
    let dx = 0, dy = 0, dz = 0;
    if (p.layer === 'wood') {
      if (n.includes('countertop') || p.bbox[2] > 780) dz = 220;
      else if (p.bbox[2] > 350) { dx = -160; dz = 40; }
      else { dx = -160; dz = -30; }
    } else if (p.layer === 'accessories') {
      dx = p.bbox[0] < 100 ? -210 : 200;
    } else if (p.layer === 'pegboard') {
      dy = -170;
      if (p.bbox[2] > 1155) dz = 55;
    } else if (p.layer === 'hood') {
      dz = 190;
      if (n.includes('opal pmma')) dz = 280;
      else if (n.includes('channel') || n.includes('lens')) dz = 135;
    } else if (p.layer === 'basket') {
      dy = -210; dz = 60;
    } else if (p.layer === 'middle_drawer') {
      dy = -170;
      if (n.includes('pmma')) dy -= 115;
      else if (n.includes('plywood floor') || n.includes('tpdq')) dz -= 75;
    } else if (p.layer === 'lower_drawer') {
      dy = -170; dz = -35;
      if (n.includes('pmma')) dy -= 115;
      else if (n.includes('plywood floor') || n.includes('tpdq')) dz -= 75;
    }
    return [dx * t, dy * t, dz * t];
  }
  function getViewerPartOffset(p) {
    const k = getViewerKinematicOffset(p);
    if (vState.explode <= 0.001) return k;
    const e = getViewerExplodeOffset(p);
    return [k[0]+e[0], k[1]+e[1], k[2]+e[2]];
  }
  function getViewerWorldBox(p, includeExplode = false) {
    const off = includeExplode ? getViewerPartOffset(p) : getViewerKinematicOffset(p);
    const b = p.bbox;
    return [b[0]+off[0], b[1]+off[1], b[2]+off[2], b[3]+off[0], b[4]+off[1], b[5]+off[2]];
  }
  function getClipUniform() {
    if (app.mode !== 'viewer' || vState.clipAxis === 'none') return [0, 0, 0, 0];
    const s = vState.clipFlip ? -1 : 1;
    const w = vState.clipFlip ? -vState.clipPos : vState.clipPos;
    if (vState.clipAxis === 'x') return [s, 0, 0, w];
    if (vState.clipAxis === 'y') return [0, s, 0, w];
    return [0, 0, s, w];
  }
  function isViewerPartVisible(p, idx) {
    if (vState.hiddenParts.has(idx)) return false;
    if (!vState.visible[p.layer]) return false;
    if (vState.activeIssueId === 5 && p.layer === 'rails') {
      if (0.5 * (p.bbox[2] + p.bbox[5]) > 220) return false;
    }
    return true;
  }
  function resolveViewerMat(p, idx) {
    if (vState.ghostParts.has(idx)) return HL_MATS.ghost;
    if (idx === vState.measureA) return HL_MATS.measureA;
    if (idx === vState.measureB) return HL_MATS.measureB;
    if (vState.showClashBoxes && vState.clashingIdxSet.has(idx)) return HL_MATS.clash;
    if (idx === vState.selectedIdx) return HL_MATS.selected;
    if (vState.auditMode) {
      const id = vState.activeIssueId;
      if (vState.xray && id === 2 && p.tags.has('f07_f09')) return HL_MATS.ghost;
      if (id === 1) { if (p.tags.has('fix_f08')) return HL_MATS.green; if (p.vMove === 'lower_mid') return HL_MATS.blue; }
      else if (id === 2) { if (p.tags.has('fix_f12_f13')) return HL_MATS.green; }
      else if (id === 3) { if (p.tags.has('fix_pegboard')) return HL_MATS.green; }
      else if (id === 4) { if (p.tags.has('fix_led_clip')) return HL_MATS.green; }
      else if (id === 5) {
        if (p.tags.has('fix_drawer_side')) return HL_MATS.green;
        if (p.tags.has('tpdh_206')) return HL_MATS.blue;
        if (p.tags.has('rail_stage')) return HL_MATS.orange;
      }
      else if (id === 6) { if (p.layer === 'rails') return HL_MATS.green; }
      else if (id === 7) { if (p.tags.has('fix_hood_tpdh')) return HL_MATS.green; }
      else if (id === 8) { if (p.tags.has('fix_drawer_std')) return HL_MATS.green; if (p.tags.has('tpdh_206')) return HL_MATS.blue; }
      else if (id === 9) { if (p.tags.has('fix_board_std')) return HL_MATS.green; }
      else {
        if (p.tags.has('tpdh_206') || p.name.includes('TPER-308')) return HL_MATS.blue;
        if (p.tags.has('concealed')) return HL_MATS.green;
      }
    }
    return BASE_MATS[p.mat] || BASE_MATS.hardware;
  }

  // Real-time AABB Clash Detection (same verified criteria as step_3d_viewer.html)
  function aabbIntersect(a, b, tol) {
    const x0 = Math.max(a[0], b[0]), x1 = Math.min(a[3], b[3]);
    const y0 = Math.max(a[1], b[1]), y1 = Math.min(a[4], b[4]);
    const z0 = Math.max(a[2], b[2]), z1 = Math.min(a[5], b[5]);
    if (x1 - x0 > tol && y1 - y0 > tol && z1 - z0 > tol) return { box: [x0,y0,z0,x1,y1,z1], size: [x1-x0,y1-y0,z1-z0] };
    return null;
  }
  function isFastenerName(name) {
    const n = name.toLowerCase();
    return n.includes('screw') || n.includes('nut') || n.includes('washer') || n.includes('cap') || n.includes('stud');
  }
  function shortName(name) {
    return name.replace('JLCFA DHJY-D-L350 OEM (350 mm) | ', '').split(' | ')[0];
  }
  function computeStaticClashes() {
    const res = [], statics = [];
    for (let i = 0; i < parts.length; i++) if (!parts[i].vMove) statics.push(i);
    for (let ia = 0; ia < statics.length; ia++) {
      const i = statics[ia], a = parts[i], na = a.name.toLowerCase();
      const fa = isFastenerName(a.name);
      if (fa && !na.includes('locknut')) continue;
      if (na.includes('foot') || na.includes('l-slot connector') || na.includes('tpez-308') || na.includes('slotted angle') || na.includes('end connector') || na.includes('l-clip')) continue;
      for (let ib = ia + 1; ib < statics.length; ib++) {
        const j = statics[ib], b = parts[j], nb = b.name.toLowerCase();
        const fb = isFastenerName(b.name);
        if (fa && fb) continue;
        if (fb && !nb.includes('locknut')) continue;
        if (nb.includes('foot') || nb.includes('l-slot connector') || nb.includes('tpez-308') || nb.includes('slotted angle') || nb.includes('end connector') || nb.includes('l-clip')) continue;
        if ((na.includes('countertop') && nb.includes('upright')) || (nb.includes('countertop') && na.includes('upright'))) continue;
        const hit = aabbIntersect(a.bbox, b.bbox, 0.5);
        if (hit) res.push({ a: i, b: j, box: hit.box, size: hit.size, kind: 'static' });
      }
    }
    vState.staticClashes = res;
  }
  function computeDynamicClashes() {
    const res = [], hitByGroup = { lower: 0, middle: 0, basket: 0 };
    const movers = [], statics = [];
    for (let i = 0; i < parts.length; i++) (parts[i].vMove ? movers : statics).push(i);
    for (const i of movers) {
      const a = parts[i], ba = getViewerWorldBox(a, false);
      const grp = a.vMove.startsWith('lower') ? 'lower' : a.vMove.startsWith('middle') ? 'middle' : 'basket';
      for (const j of statics) {
        const b = parts[j];
        if (a.layer === 'rails' && b.layer === 'rails') continue;
        if (b.name.toLowerCase().includes('l-slot connector')) continue;
        const hit = aabbIntersect(ba, b.bbox, 0.35);
        if (hit) { res.push({ a: i, b: j, box: hit.box, size: hit.size, group: grp, kind: 'dynamic' }); hitByGroup[grp]++; }
      }
    }
    vState.dynamicClashes = res;
    const s = new Set();
    for (const c of res) { s.add(c.a); s.add(c.b); }
    vState.clashingIdxSet = s;
    for (const k of ['lower', 'middle', 'basket']) {
      document.getElementById('v-badge-' + k).classList.toggle('hidden', hitByGroup[k] === 0);
    }
    renderClashUI();
  }
  function focusOnClash(c) {
    const b = c.box;
    vState.selectedIdx = c.a; updateViewerSelectionUI();
    flyTo({
      target: [0.5*(b[0]+b[3]), 0.5*(b[1]+b[4]), 0.5*(b[2]+b[5])],
      yaw: 0.5*(b[1]+b[4]) > 300 ? 2.3 : -0.62, pitch: 0.22, dist: 360,
    });
  }
  function renderClashUI() {
    const dyn = vState.dynamicClashes, sta = vState.staticClashes;
    const dot = document.getElementById('v-clash-dot');
    const sum = document.getElementById('v-clash-summary');
    const pill = document.getElementById('v-clash-pill');
    const jump = document.getElementById('v-jump-clash');
    if (dyn.length > 0) {
      dot.style.background = 'var(--danger)'; pill.classList.add('clash-pulse');
      const maxPen = Math.max(...dyn.map(c => Math.min(...c.size)));
      sum.textContent = `动态碰撞 ${dyn.length} 处（穿透 ${maxPen.toFixed(1)} mm）`;
      jump.classList.remove('hidden'); jump.onclick = () => focusOnClash(dyn[0]);
    } else if (sta.length > 0) {
      dot.style.background = 'var(--warning)'; pill.classList.remove('clash-pulse');
      sum.textContent = `当前无动态碰撞 · 全机存在 ${sta.length} 处静态穿模`;
      jump.classList.remove('hidden'); jump.onclick = () => focusOnClash(sta[0]);
    } else {
      dot.style.background = 'var(--success)'; pill.classList.remove('clash-pulse');
      sum.textContent = 'v2.3 全原厂实模验收通过：静态 0 穿模 · 动态 0 碰撞';
      jump.classList.add('hidden');
    }
    document.getElementById('v-dyn-clash-cnt').textContent = dyn.length;
    const dynEl = document.getElementById('v-dyn-clash-list');
    if (!dyn.length) {
      dynEl.innerHTML = `<div style="padding:6px 8px;border-radius:6px;background:var(--card);border:1px solid var(--border);color:var(--muted);">当前拉出位置 0 动态碰撞。三层 0–350 mm 全行程已验证无干涉！</div>`;
    } else {
      const grouped = new Map();
      for (const c of dyn) {
        const key = `${shortName(parts[c.a].name)} × ${shortName(parts[c.b].name)}`;
        if (!grouped.has(key)) grouped.set(key, c);
      }
      dynEl.innerHTML = '';
      for (const [label, c] of grouped) {
        const btn = document.createElement('button');
        btn.className = 'v-btn'; btn.style.textAlign = 'left';
        btn.innerHTML = `<div style="font-weight:600;">${label}</div><div class="mono" style="color:var(--danger);">重叠 ${c.size[0].toFixed(1)}×${c.size[1].toFixed(1)}×${c.size[2].toFixed(1)} mm</div>`;
        btn.addEventListener('click', () => focusOnClash(c));
        dynEl.appendChild(btn);
      }
    }
    document.getElementById('v-sta-clash-cnt').textContent = sta.length;
    const staEl = document.getElementById('v-sta-clash-list');
    if (!sta.length) {
      staEl.innerHTML = `<div style="padding:6px 8px;border-radius:6px;background:var(--card);border:1px solid rgba(34,197,94,0.45);color:var(--success);">✓ 全机静态穿模已清零（0 处干涉）</div>`;
    } else {
      staEl.innerHTML = '';
      for (const c of sta.slice(0, 8)) {
        const btn = document.createElement('button');
        btn.className = 'v-btn'; btn.style.textAlign = 'left';
        btn.innerHTML = `<div>${shortName(parts[c.a].name)} × ${shortName(parts[c.b].name)}</div>`;
        btn.addEventListener('click', () => focusOnClash(c));
        staEl.appendChild(btn);
      }
    }
  }

  // ==================== SHARED RENDER LOOP ====================
  function render() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const cssW = canvas.clientWidth || 1, cssH = canvas.clientHeight || 1;
    const w = Math.max(1, Math.round(cssW * dpr)), h = Math.max(1, Math.round(cssH * dpr));
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }

    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.viewport(0, 0, w, h);
    gl.clearColor(clearBg[0], clearBg[1], clearBg[2], 1.0);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST);
    gl.depthFunc(gl.LEQUAL);
    gl.depthMask(true);

    const eye = getEye();
    const fov = app.mode === 'tutorial' ? 38 : 42;
    const proj = mat4Perspective(fov * Math.PI / 180, w / Math.max(1, h), 10, 16000);
    const view = mat4LookAt(eye, app.cam.target, [0, 0, 1]);
    const vp = mat4Mul(proj, view);
    lastVP = vp;

    const showGrid = app.mode === 'tutorial' || vState.showGrid;
    if (showGrid) {
      gl.useProgram(lineProg);
      gl.uniformMatrix4fv(locLine.uVP, false, vp);
      gl.uniform4f(locLine.uColor, 0.45, 0.50, 0.58, 0.24);
      gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
      gl.bindVertexArray(gridVao);
      gl.drawArrays(gl.LINES, 0, gridLines.length / 3);
      gl.bindVertexArray(null); gl.disable(gl.BLEND);
    }

    const clip = getClipUniform();
    const opaque = [], transparent = [], trailSegs = [];

    if (app.mode === 'tutorial') {
      for (let i = 0; i < parts.length; i++) {
        const p = parts[i];
        const st = evalTutorialPart(p);
        p._st = st;
        if (!st.visible) continue;
        const m = resolveTutorialMat(p, st, i);
        if (st.trail && tState.showTrails) {
          const [x0,y0,z0,x1,y1,z1] = st.trail;
          for (let k = 0; k < 5; k++) {
            const t0 = k / 5, t1 = (k + 0.58) / 5;
            trailSegs.push(x0+(x1-x0)*t0, y0+(y1-y0)*t0, z0+(z1-z0)*t0, x0+(x1-x0)*t1, y0+(y1-y0)*t1, z0+(z1-z0)*t1);
          }
        }
        if (m.a < 0.99) transparent.push([p, st.off, m]);
        else opaque.push([p, st.off, m]);
      }
    } else {
      for (let i = 0; i < parts.length; i++) {
        const p = parts[i];
        if (!isViewerPartVisible(p, i)) continue;
        const off = getViewerPartOffset(p);
        const m = resolveViewerMat(p, i);
        if (m.a < 0.99) transparent.push([p, off, m]);
        else opaque.push([p, off, m]);
      }
    }

    gl.useProgram(mainProg);
    gl.uniformMatrix4fv(locMain.uVP, false, vp);
    gl.uniform3fv(locMain.uEye, eye);
    gl.uniform4fv(locMain.uClip, clip);

    for (const [p, off, m] of opaque) {
      gl.uniform3fv(locMain.uOffset, off);
      gl.uniform3fv(locMain.uColor, m.c);
      gl.uniform1f(locMain.uAlpha, m.a);
      gl.uniform1f(locMain.uSpec, m.spec || 0.35);
      gl.uniform1f(locMain.uShin, m.shin || 28);
      gl.uniform1f(locMain.uEmit, m.em || 0.0);
      gl.bindVertexArray(p.vao);
      gl.drawElements(gl.TRIANGLES, p.idxCount, p.idxType, 0);
    }

    if (transparent.length) {
      transparent.sort((a, b) => {
        const pa = a[0].center, pb = b[0].center;
        const da = (pa[0]-eye[0])**2 + (pa[1]-eye[1])**2 + (pa[2]-eye[2])**2;
        const db = (pb[0]-eye[0])**2 + (pb[1]-eye[1])**2 + (pb[2]-eye[2])**2;
        return db - da;
      });
      gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
      gl.depthMask(false);
      for (const [p, off, m] of transparent) {
        gl.uniform3fv(locMain.uOffset, off);
        gl.uniform3fv(locMain.uColor, m.c);
        gl.uniform1f(locMain.uAlpha, m.a);
        gl.uniform1f(locMain.uSpec, m.spec || 0.3);
        gl.uniform1f(locMain.uShin, m.shin || 24);
        gl.uniform1f(locMain.uEmit, m.em || 0.0);
        gl.bindVertexArray(p.vao);
        gl.drawElements(gl.TRIANGLES, p.idxCount, p.idxType, 0);
      }
      gl.depthMask(true); gl.disable(gl.BLEND);
    }
    gl.bindVertexArray(null);

    if (app.mode === 'tutorial') {
      if (trailSegs.length) drawLineBatch(vp, trailSegs, [0.98, 0.72, 0.12, 0.92], true);
      updateTutorialCallouts(vp, cssW, cssH);
    } else {
      if (vState.showClashBoxes && vState.explode < 0.01) {
        const bv = [];
        for (const c of vState.dynamicClashes) pushBoxEdges(bv, c.box);
        if (vState.auditMode) for (const c of vState.staticClashes) pushBoxEdges(bv, c.box);
        if (bv.length) drawLineBatch(vp, bv, [1.0, 0.14, 0.25, 0.95], false);
      }
      if (vState.clipAxis !== 'none') {
        const p = vState.clipPos;
        let fr = [];
        if (vState.clipAxis === 'x') fr = [p,-360,0, p,500,0, p,500,0, p,500,1500, p,500,1500, p,-360,1500, p,-360,1500, p,-360,0];
        else if (vState.clipAxis === 'y') fr = [-40,p,0, 1020,p,0, 1020,p,0, 1020,p,1500, 1020,p,1500, -40,p,1500, -40,p,1500, -40,p,0];
        else fr = [-40,-360,p, 1020,-360,p, 1020,-360,p, 1020,500,p, 1020,500,p, -40,500,p, -40,500,p, -40,-360,p];
        drawLineBatch(vp, fr, [0.15, 0.78, 0.92, 0.85], true);
      }
      if (vState.measureA >= 0 && vState.measureB >= 0) {
        const ba = getViewerWorldBox(parts[vState.measureA], true);
        const bb = getViewerWorldBox(parts[vState.measureB], true);
        const mv = [0.5*(ba[0]+ba[3]),0.5*(ba[1]+ba[4]),0.5*(ba[2]+ba[5]), 0.5*(bb[0]+bb[3]),0.5*(bb[1]+bb[4]),0.5*(bb[2]+bb[5])];
        pushBoxEdges(mv, ba); pushBoxEdges(mv, bb);
        drawLineBatch(vp, mv, [0.12, 0.92, 0.96, 0.95], false);
      }
      updateViewerPins(vp, cssW, cssH);
    }
  }

  function updateTutorialCallouts(vp, cssW, cssH) {
    const layer = document.getElementById('callouts-layer');
    layer.innerHTML = '';
    if (!tState.showCallouts) return;
    const step = STEPS[tState.stepIdx];
    const n = step.phases.length;
    const activePhase = Math.min(n - 1, Math.floor(tState.progress * n));
    for (const c of (step.callouts || [])) {
      if (c.phase !== activePhase && tState.progress < 0.995) continue;
      const pr = projectPoint(vp, c.pos, cssW, cssH);
      if (!pr || !pr.visible) continue;
      const el = document.createElement('div');
      el.className = 'callout-pin';
      el.textContent = c.text;
      el.style.left = `${pr.sx}px`; el.style.top = `${pr.sy - 8}px`;
      layer.appendChild(el);
    }
  }

  const pinsLayer = document.getElementById('pins-layer');
  const pinEls = new Map();
  function buildViewerPins() {
    pinsLayer.innerHTML = '';
    for (const iss of ISSUES) {
      const el = document.createElement('button');
      el.type = 'button'; el.className = 'pin-marker';
      el.style.background = iss.color;
      el.title = `#${iss.id} [${iss.sev}] ${iss.title}`;
      el.textContent = `#${iss.id}`;
      el.addEventListener('click', e => { e.stopPropagation(); selectIssue(iss.id); });
      pinsLayer.appendChild(el);
      pinEls.set(iss.id, el);
    }
  }
  function updateViewerPins(vp, cssW, cssH) {
    pinsLayer.classList.toggle('hidden', !vState.showPins);
    if (!vState.showPins) return;
    for (const iss of ISSUES) {
      const el = pinEls.get(iss.id);
      if (!el) continue;
      if (vState.sevFilter !== 'all' && iss.sev !== vState.sevFilter) { el.style.display = 'none'; continue; }
      const p = iss.anchor.slice();
      if (iss.anchorMove === 'lower') p[1] -= vState.pull.lower;
      else if (iss.anchorMove === 'middle') p[1] -= vState.pull.middle;
      else if (iss.anchorMove === 'basket') p[1] -= vState.pull.basket;
      const pr = projectPoint(vp, p, cssW, cssH);
      if (!pr || !pr.visible) { el.style.display = 'none'; continue; }
      el.style.display = 'inline-flex';
      el.style.left = `${pr.sx.toFixed(1)}px`; el.style.top = `${pr.sy.toFixed(1)}px`;
      const done = vState.checkedIssues.has(iss.id);
      el.style.opacity = done && vState.activeIssueId !== iss.id ? '0.45' : '1';
      el.classList.toggle('active', vState.activeIssueId === iss.id);
      el.textContent = done ? `✓#${iss.id}` : `#${iss.id}`;
    }
  }

  function pickPartAt(clientX, clientY) {
    if (!lastVP || !parts.length) return -1;
    const rect = canvas.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.max(1, Math.round(rect.width * dpr)), h = Math.max(1, Math.round(rect.height * dpr));
    resizePick(w, h);
    const px = Math.floor((clientX - rect.left) * dpr);
    const py = h - 1 - Math.floor((clientY - rect.top) * dpr);
    if (px < 0 || py < 0 || px >= w || py >= h) return -1;

    gl.bindFramebuffer(gl.FRAMEBUFFER, pickFbo);
    gl.viewport(0, 0, w, h);
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.depthMask(true);

    gl.useProgram(pickProg);
    gl.uniformMatrix4fv(locPick.uVP, false, lastVP);
    gl.uniform4fv(locPick.uClip, getClipUniform());

    for (let i = 0; i < parts.length; i++) {
      const p = parts[i];
      let off = null;
      if (app.mode === 'tutorial') {
        if (!p._st || !p._st.visible || p._st.ghost) continue;
        off = p._st.off;
      } else {
        if (!isViewerPartVisible(p, i)) continue;
        if (resolveViewerMat(p, i) === HL_MATS.ghost) continue;
        off = getViewerPartOffset(p);
      }
      const id = i + 1;
      gl.uniform3fv(locPick.uOffset, off);
      gl.uniform3f(locPick.uIdColor, (id & 255)/255, ((id>>8)&255)/255, ((id>>16)&255)/255);
      gl.bindVertexArray(p.vao);
      gl.drawElements(gl.TRIANGLES, p.idxCount, p.idxType, 0);
    }
    gl.bindVertexArray(null);
    const pixel = new Uint8Array(4);
    gl.readPixels(px, py, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pixel);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    const hitId = pixel[0] + (pixel[1] << 8) + (pixel[2] << 16);
    return hitId > 0 && hitId <= parts.length ? hitId - 1 : -1;
  }

  // ==================== TUTORIAL UI & EVENTS ====================
  const timelineSlider = document.getElementById('step-timeline');
  function syncSliderStyle() {
    const val = Math.round(tState.progress * 1000);
    timelineSlider.value = val;
    timelineSlider.style.setProperty('--attr-min', '0');
    timelineSlider.style.setProperty('--attr-max', '1000');
    timelineSlider.style.setProperty('--control-value', String(val));
    const pct = Math.round(tState.progress * 100);
    timelineSlider.setAttribute('aria-valuetext', `${pct}%`);
    document.getElementById('timeline-pct').textContent = `${pct}%`;
  }
  function syncPhaseUI() {
    const step = STEPS[tState.stepIdx];
    const n = step.phases.length;
    const activePhase = Math.min(n - 1, Math.floor(tState.progress * n));
    document.getElementById('hud-phase-name').textContent = step.phases[activePhase].name;
    document.querySelectorAll('#phase-pills .phase-pill').forEach((el, idx) => {
      el.classList.toggle('active', idx === activePhase);
      el.classList.toggle('done', idx < activePhase || tState.progress >= 0.998);
    });
    document.querySelectorAll('#seq-list .seq-item').forEach((el, idx) => el.classList.toggle('active', idx === activePhase));
    syncSliderStyle();
  }
  function syncPlayButton() {
    document.getElementById('btn-play').textContent = tState.playing ? '⏸ 暂停' : '▶ 播放动画';
  }
  function renderStepTree() {
    const tree = document.getElementById('pane-tree');
    tree.innerHTML = '';
    for (const g of [
      { key: 'bench', label: '第一阶段 · 桌面模块化预装（相同框架先独立组装）' },
      { key: 'integrate', label: '第二阶段 · 整机合拢与模块化集成' },
    ]) {
      const h = document.createElement('div'); h.className = 'group-header'; h.textContent = g.label; tree.appendChild(h);
      STEPS.forEach((s, idx) => {
        if (s.group !== g.key) return;
        const card = document.createElement('div');
        card.className = 'step-card' + (idx === tState.stepIdx ? ' active' : '') + (tState.completedSteps.has(s.id) ? ' checked' : '');
        card.innerHTML = `<div class="step-card-num">${tState.completedSteps.has(s.id) ? '✓' : idx + 1}</div>
          <div class="step-card-info"><div class="step-card-title">${s.badge} · ${s.title}</div><div class="step-card-sub">${s.repeatBadge}</div></div>`;
        card.addEventListener('click', () => loadStep(idx, true));
        tree.appendChild(card);
      });
    }
  }
  function loadStep(idx, autoPlay = true) {
    tState.stepIdx = Math.max(0, Math.min(STEPS.length - 1, idx));
    tState.progress = 0; tState.playing = autoPlay; tState.macroCam = false; tState.selectedPart = -1;
    const step = STEPS[tState.stepIdx];
    const badge = document.getElementById('hud-badge');
    badge.textContent = step.badge;
    badge.className = 'badge ' + (step.group === 'bench' ? 'badge-bench' : 'badge-int');
    document.getElementById('sb-repeat-badge').textContent = step.repeatBadge;
    document.getElementById('hud-title').textContent = step.title;
    document.getElementById('step-counter').textContent = `${tState.stepIdx + 1} / ${STEPS.length}`;
    document.getElementById('sb-progress-fill').style.width = `${((tState.stepIdx + 1) / STEPS.length) * 100}%`;
    document.getElementById('chk-step-done').checked = tState.completedSteps.has(step.id);

    const macroBtn = document.getElementById('btn-cam-macro');
    macroBtn.textContent = '🔍 微距看小件';
    macroBtn.title = step.macroLabel || '拉近特写查看垫片、螺母、螺钉安装顺序';
    macroBtn.setAttribute('aria-pressed', 'false');
    document.getElementById('btn-cam-overview').setAttribute('aria-pressed', 'true');

    document.getElementById('btn-prev-step').disabled = (tState.stepIdx === 0);
    document.getElementById('btn-next-step').disabled = (tState.stepIdx === STEPS.length - 1);
    document.getElementById('pull-bar').classList.toggle('visible', step.id === 'I7');

    const pills = document.getElementById('phase-pills'), seqList = document.getElementById('seq-list');
    pills.innerHTML = ''; seqList.innerHTML = '';
    step.phases.forEach((ph, pIdx) => {
      const pill = document.createElement('button');
      pill.type = 'button'; pill.className = 'phase-pill'; pill.textContent = ph.name;
      pill.addEventListener('click', () => jumpToPhase(pIdx, false));
      pills.appendChild(pill);
      const li = document.createElement('li'); li.className = 'seq-item';
      li.innerHTML = `<div class="seq-item-title">${ph.name}</div><div class="seq-item-desc">${ph.desc}</div>`;
      li.addEventListener('click', () => jumpToPhase(pIdx, true));
      seqList.appendChild(li);
    });
    document.getElementById('bom-list').innerHTML = step.bom.map(line => `<li>${line}</li>`).join('');
    document.getElementById('tip-box').innerHTML = `<strong>防返工提醒：</strong>${step.tip}`;
    syncPlayButton(); syncPhaseUI(); renderStepTree(); flyTo(step.camOverview); needsRender = true;
  }
  function jumpToPhase(pIdx, zoomMacro) {
    const step = STEPS[tState.stepIdx];
    tState.progress = (pIdx + 0.02) / step.phases.length;
    tState.playing = true; syncPlayButton(); syncPhaseUI();
    if (zoomMacro && step.camMacro) {
      tState.macroCam = true;
      document.getElementById('btn-cam-macro').setAttribute('aria-pressed', 'true');
      document.getElementById('btn-cam-overview').setAttribute('aria-pressed', 'false');
      flyTo(step.camMacro);
    }
    needsRender = true;
  }

  document.getElementById('btn-cam-overview').addEventListener('click', () => {
    tState.macroCam = false;
    document.getElementById('btn-cam-overview').setAttribute('aria-pressed', 'true');
    document.getElementById('btn-cam-macro').setAttribute('aria-pressed', 'false');
    flyTo(STEPS[tState.stepIdx].camOverview);
  });
  document.getElementById('btn-cam-macro').addEventListener('click', () => {
    tState.macroCam = true;
    document.getElementById('btn-cam-macro').setAttribute('aria-pressed', 'true');
    document.getElementById('btn-cam-overview').setAttribute('aria-pressed', 'false');
    flyTo(STEPS[tState.stepIdx].camMacro || STEPS[tState.stepIdx].camOverview);
  });
  function wireTutToggle(id, prop, label) {
    const btn = document.getElementById(id);
    btn.addEventListener('click', () => {
      tState[prop] = !tState[prop];
      btn.setAttribute('aria-pressed', String(tState[prop]));
      needsRender = true; announce(`${label}${tState[prop] ? '已开启' : '已关闭'}`);
    });
  }
  wireTutToggle('btn-ghost-ctx', 'showGhostCtx', '整机参考虚影');
  wireTutToggle('btn-trails', 'showTrails', '装配轨迹线');
  wireTutToggle('btn-callouts', 'showCallouts', '3D 顺序标牌');
  wireTutToggle('btn-xray', 'xrayProfiles', '透视看槽内件');

  document.getElementById('btn-prev-step').addEventListener('click', () => loadStep(tState.stepIdx - 1, true));
  document.getElementById('btn-next-step').addEventListener('click', () => { tState.completedSteps.add(STEPS[tState.stepIdx].id); loadStep(tState.stepIdx + 1, true); });
  document.getElementById('btn-play').addEventListener('click', () => {
    if (tState.progress >= 0.998) tState.progress = 0;
    tState.playing = !tState.playing; syncPlayButton(); needsRender = true;
  });
  document.getElementById('btn-replay').addEventListener('click', () => { tState.progress = 0; tState.playing = true; syncPlayButton(); syncPhaseUI(); needsRender = true; });
  document.querySelectorAll('.speed-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      tState.speed = Number(btn.dataset.speed);
      document.querySelectorAll('.speed-btn').forEach(b => b.setAttribute('aria-pressed', String(b === btn)));
    });
  });
  timelineSlider.addEventListener('input', () => { tState.playing = false; tState.progress = Number(timelineSlider.value) / 1000; syncPlayButton(); syncPhaseUI(); needsRender = true; });
  document.getElementById('chk-step-done').addEventListener('change', e => {
    const id = STEPS[tState.stepIdx].id;
    if (e.target.checked) tState.completedSteps.add(id); else tState.completedSteps.delete(id);
    renderStepTree();
  });
  const tabDetail = document.getElementById('tab-detail'), tabTree = document.getElementById('tab-tree');
  tabDetail.addEventListener('click', () => {
    tabDetail.setAttribute('aria-selected', 'true'); tabTree.setAttribute('aria-selected', 'false');
    document.getElementById('pane-detail').classList.remove('hidden'); document.getElementById('pane-tree').classList.add('hidden');
  });
  tabTree.addEventListener('click', () => {
    tabDetail.setAttribute('aria-selected', 'false'); tabTree.setAttribute('aria-selected', 'true');
    document.getElementById('pane-detail').classList.add('hidden'); document.getElementById('pane-tree').classList.remove('hidden');
  });
  for (const key of ['lower', 'middle', 'basket']) {
    const el = document.getElementById('t-pull-' + key);
    el.addEventListener('input', () => { tState.pull[key] = Number(el.value); document.getElementById('t-v-pull-' + key).textContent = el.value; needsRender = true; });
  }

  // ==================== STEP 3D VIEWER UI & EVENTS ====================
  function setViewerTool(t) {
    vState.tool = t;
    document.getElementById('v-tool-orbit').setAttribute('aria-pressed', String(t === 'orbit'));
    document.getElementById('v-tool-pull').setAttribute('aria-pressed', String(t === 'pull'));
    document.getElementById('v-tool-measure').setAttribute('aria-pressed', String(t === 'measure'));
    canvas.classList.toggle('drag-drawer', app.mode === 'viewer' && t === 'pull');
    canvas.classList.toggle('measure-mode', app.mode === 'viewer' && t === 'measure');
    updateMeasureUI();
  }
  document.getElementById('v-tool-orbit').addEventListener('click', () => setViewerTool('orbit'));
  document.getElementById('v-tool-pull').addEventListener('click', () => setViewerTool('pull'));
  document.getElementById('v-tool-measure').addEventListener('click', () => setViewerTool('measure'));

  document.getElementById('v-toggle-pins').addEventListener('click', e => {
    vState.showPins = !vState.showPins;
    e.currentTarget.setAttribute('aria-pressed', String(vState.showPins));
    needsRender = true;
  });
  function stepIssue(delta) {
    const filtered = ISSUES.filter(i => vState.sevFilter === 'all' || i.sev === vState.sevFilter);
    if (!filtered.length) return;
    const cur = filtered.findIndex(i => i.id === vState.activeIssueId);
    const next = cur < 0 ? (delta > 0 ? 0 : filtered.length - 1) : (cur + delta + filtered.length) % filtered.length;
    selectIssue(filtered[next].id);
  }
  document.getElementById('v-prev-issue').addEventListener('click', () => stepIssue(-1));
  document.getElementById('v-next-issue').addEventListener('click', () => stepIssue(1));
  document.getElementById('v-idc-next').addEventListener('click', () => stepIssue(1));
  document.getElementById('v-idc-close').addEventListener('click', () => {
    vState.activeIssueId = null; document.getElementById('v-issue-card').classList.add('hidden'); renderIssueCards(); needsRender = true;
  });
  document.getElementById('v-idc-check').addEventListener('change', e => {
    if (vState.activeIssueId != null) toggleIssueCheck(vState.activeIssueId, e.target.checked);
  });

  function renderIssueCards() {
    const container = document.getElementById('v-issue-cards');
    container.innerHTML = '';
    const filtered = ISSUES.filter(i => vState.sevFilter === 'all' || i.sev === vState.sevFilter);
    for (const iss of filtered) {
      const active = vState.activeIssueId === iss.id, done = vState.checkedIssues.has(iss.id);
      const card = document.createElement('div');
      card.className = 'issue-card' + (active ? ' active' : '') + (done ? ' done' : '');
      card.innerHTML = `
        <div class="row-between" style="align-items:flex-start;">
          <div style="display:flex;align-items:flex-start;gap:6px;min-width:0;">
            <span class="badge" style="background:${iss.color};color:#fff;flex-shrink:0;">#${iss.id} ${iss.sev}</span>
            <strong style="font-size:12px;line-height:1.35;${done ? 'text-decoration:line-through;' : ''}">${iss.title}</strong>
          </div>
          <input type="checkbox" ${done ? 'checked' : ''} class="issue-chk" style="accent-color:var(--primary);margin-top:2px;flex-shrink:0;" />
        </div>
        <div style="font-size:11px;color:var(--muted);line-height:1.4;">${iss.short}</div>
        <div style="font-size:11px;padding-top:4px;border-top:1px solid var(--border);line-height:1.4;">
          <strong style="color:var(--success);">已改：</strong>${iss.fix}
        </div>`;
      card.querySelector('.issue-chk').addEventListener('click', e => { e.stopPropagation(); toggleIssueCheck(iss.id, e.target.checked); });
      card.addEventListener('click', () => selectIssue(iss.id));
      container.appendChild(card);
    }
    const cnt = vState.checkedIssues.size;
    document.getElementById('v-review-progress').textContent = `已确认 ${cnt}/${ISSUES.length}`;
    document.getElementById('v-review-bar').style.width = `${(cnt / ISSUES.length) * 100}%`;
  }
  function toggleIssueCheck(id, checked) {
    if (checked) vState.checkedIssues.add(id); else vState.checkedIssues.delete(id);
    if (vState.activeIssueId === id) document.getElementById('v-idc-check').checked = checked;
    renderIssueCards(); needsRender = true;
  }
  function selectIssue(id) {
    const iss = ISSUES.find(x => x.id === id);
    if (!iss) return;
    vState.activeIssueId = id; vState.animPlaying = false; syncViewerPlayBtn();
    setClipAxis('none'); vState.hiddenParts.clear(); vState.ghostParts.clear();
    flyTo(iss.cam);
    vState.auditMode = true; vState.xray = iss.xray;
    document.getElementById('v-chk-xray').checked = vState.xray;
    syncViewerModeBtns();
    if (vState.autoDemoOnIssue) {
      setExplodePct(Math.round((iss.explode || 0) * 100));
      vState.pull = { ...iss.pull }; vState.animPhase = iss.pull.lower;
      for (const k of ['lower', 'middle', 'basket']) {
        document.getElementById('v-pull-' + k).value = vState.pull[k];
        document.getElementById('v-val-' + k).textContent = `${vState.pull[k]} mm`;
      }
      if (iss.visible) vState.visible = { ...iss.visible };
      else for (const l of LAYERS) vState.visible[l.id] = true;
      syncLayerCheckboxes(); computeDynamicClashes();
    }
    const card = document.getElementById('v-issue-card');
    const b = document.getElementById('v-idc-badge');
    b.textContent = `#${iss.id} ${iss.sevLabel}`; b.style.background = iss.color;
    document.getElementById('v-idc-title').textContent = iss.title;
    document.getElementById('v-idc-problem').textContent = iss.problem;
    document.getElementById('v-idc-fix').textContent = iss.fix;
    document.getElementById('v-idc-check').checked = vState.checkedIssues.has(id);
    const act = document.getElementById('v-idc-action');
    if (iss.actionLabel && iss.runAction) { act.textContent = iss.actionLabel; act.classList.remove('hidden'); act.onclick = iss.runAction; }
    else act.classList.add('hidden');
    card.classList.remove('hidden');
    renderIssueCards(); needsRender = true;
  }
  function resetViewerOverview() {
    vState.activeIssueId = null; vState.animPlaying = false; syncViewerPlayBtn();
    setClipAxis('none'); setExplodePct(0);
    for (const k of ['lower', 'middle', 'basket']) setViewerPull(k, 0);
    for (const l of LAYERS) vState.visible[l.id] = true;
    vState.hiddenParts.clear(); vState.ghostParts.clear();
    syncLayerCheckboxes(); document.getElementById('v-issue-card').classList.add('hidden');
    flyTo({ target: [485, 225, 740], yaw: -0.62, pitch: 0.28, dist: 2480 });
    renderIssueCards(); needsRender = true;
  }
  document.getElementById('v-reset-overview').addEventListener('click', resetViewerOverview);
  document.getElementById('v-chk-auto-demo').addEventListener('change', e => { vState.autoDemoOnIssue = e.target.checked; });
  document.querySelectorAll('.sev-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      vState.sevFilter = btn.dataset.sev;
      document.querySelectorAll('.sev-btn').forEach(b => b.classList.toggle('primary', b === btn));
      renderIssueCards(); needsRender = true;
    });
  });

  // Viewer Sidebar Tabs
  document.querySelectorAll('.vtab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const target = btn.dataset.vtab;
      document.querySelectorAll('.vtab-btn').forEach(b => b.setAttribute('aria-selected', String(b === btn)));
      document.querySelectorAll('.vpane').forEach(p => p.classList.toggle('hidden', p.id !== 'vpane-' + target));
    });
  });

  // Viewer Pull & Collision Controls
  function setViewerPull(layer, value) {
    const clamped = Math.max(0, Math.min(350, Math.round(value)));
    vState.pull[layer] = clamped;
    document.getElementById('v-pull-' + layer).value = clamped;
    document.getElementById('v-val-' + layer).textContent = `${clamped} mm`;
    computeDynamicClashes();
    if (vState.selectedIdx >= 0) updateViewerSelectionUI();
    if (vState.measureA >= 0 && vState.measureB >= 0) updateMeasureUI();
    needsRender = true;
  }
  function syncViewerPlayBtn() {
    document.getElementById('v-anim-play').textContent = vState.animPlaying ? '⏸ 暂停推拉检验' : '▶ 自动推拉检验';
  }
  document.getElementById('v-anim-play').addEventListener('click', () => { vState.animPlaying = !vState.animPlaying; syncViewerPlayBtn(); });
  document.getElementById('v-step-fwd').addEventListener('click', () => {
    vState.animPlaying = false; syncViewerPlayBtn();
    const nxt = Math.min(350, Math.max(vState.pull.lower, vState.pull.middle, vState.pull.basket) + 5);
    vState.animPhase = nxt; for (const k of ['lower','middle','basket']) setViewerPull(k, nxt);
  });
  document.getElementById('v-step-bwd').addEventListener('click', () => {
    vState.animPlaying = false; syncViewerPlayBtn();
    const nxt = Math.max(0, Math.min(vState.pull.lower, vState.pull.middle, vState.pull.basket) - 5);
    vState.animPhase = nxt; for (const k of ['lower','middle','basket']) setViewerPull(k, nxt);
  });
  document.getElementById('v-pull-all').addEventListener('click', () => {
    vState.animPlaying = false; syncViewerPlayBtn(); vState.animPhase = 260;
    for (const k of ['lower','middle','basket']) setViewerPull(k, 260);
  });
  document.getElementById('v-reset-pull').addEventListener('click', () => {
    vState.animPlaying = false; syncViewerPlayBtn(); vState.animPhase = 0;
    for (const k of ['lower','middle','basket']) setViewerPull(k, 0);
  });
  for (const k of ['lower','middle','basket']) {
    document.getElementById('v-pull-' + k).addEventListener('input', e => {
      vState.animPlaying = false; syncViewerPlayBtn(); setViewerPull(k, Number(e.target.value));
    });
  }
  document.getElementById('v-chk-stop-clash').addEventListener('change', e => { vState.stopOnClash = e.target.checked; });
  document.getElementById('v-chk-clash-box').addEventListener('change', e => { vState.showClashBoxes = e.target.checked; needsRender = true; });

  // Viewer Explode & Section Clip
  function setExplodePct(pct) {
    vState.explode = pct / 100;
    document.getElementById('v-slider-explode').value = pct;
    document.getElementById('v-val-explode').textContent = `${pct}%`;
    if (vState.selectedIdx >= 0) updateViewerSelectionUI();
    needsRender = true;
  }
  document.getElementById('v-slider-explode').addEventListener('input', e => setExplodePct(Number(e.target.value)));
  document.getElementById('v-reset-explode').addEventListener('click', () => setExplodePct(0));
  document.querySelectorAll('.exp-quick').forEach(b => b.addEventListener('click', () => setExplodePct(Number(b.dataset.exp))));

  function setClipAxis(axis) {
    vState.clipAxis = axis;
    document.querySelectorAll('.clip-axis-btn').forEach(b => b.classList.toggle('primary', b.dataset.clip === axis));
    const ctrl = document.getElementById('v-clip-controls'), slider = document.getElementById('v-slider-clip');
    if (axis === 'none') {
      ctrl.classList.add('disabled-area'); document.getElementById('v-val-clip').textContent = '—';
    } else {
      ctrl.classList.remove('disabled-area');
      const [mn, mx, def] = CLIP_RANGES[axis];
      slider.min = mn; slider.max = mx; slider.value = def; vState.clipPos = def;
      document.getElementById('v-val-clip').textContent = `${axis.toUpperCase()} = ${def} mm`;
    }
    needsRender = true;
  }
  document.querySelectorAll('.clip-axis-btn').forEach(b => b.addEventListener('click', () => setClipAxis(b.dataset.clip)));
  document.getElementById('v-clip-off').addEventListener('click', () => setClipAxis('none'));
  document.getElementById('v-slider-clip').addEventListener('input', e => {
    vState.clipPos = Number(e.target.value);
    document.getElementById('v-val-clip').textContent = `${vState.clipAxis.toUpperCase()} = ${vState.clipPos} mm`;
    needsRender = true;
  });
  document.getElementById('v-chk-clip-flip').addEventListener('change', e => { vState.clipFlip = e.target.checked; needsRender = true; });

  function syncViewerModeBtns() {
    document.getElementById('v-mode-audit').classList.toggle('primary', vState.auditMode);
    document.getElementById('v-mode-real').classList.toggle('primary', !vState.auditMode);
  }
  document.getElementById('v-mode-audit').addEventListener('click', () => { vState.auditMode = true; syncViewerModeBtns(); needsRender = true; });
  document.getElementById('v-mode-real').addEventListener('click', () => { vState.auditMode = false; syncViewerModeBtns(); needsRender = true; });
  document.getElementById('v-chk-xray').addEventListener('change', e => { vState.xray = e.target.checked; needsRender = true; });
  document.getElementById('v-chk-grid').addEventListener('change', e => { vState.showGrid = e.target.checked; needsRender = true; });

  // Viewer Layers & Part Inspector
  function buildLayerCheckboxes() {
    const box = document.getElementById('v-layer-list'); box.innerHTML = '';
    for (const l of LAYERS) {
      const lbl = document.createElement('label'); lbl.className = 'layer-item';
      lbl.innerHTML = `<input type="checkbox" data-layer="${l.id}" checked /><span>${l.label}</span>`;
      lbl.querySelector('input').addEventListener('change', e => { vState.visible[l.id] = e.target.checked; needsRender = true; });
      box.appendChild(lbl);
    }
  }
  function syncLayerCheckboxes() {
    document.querySelectorAll('#v-layer-list input[data-layer]').forEach(inp => { inp.checked = !!vState.visible[inp.dataset.layer]; });
  }
  document.getElementById('v-all-layers').addEventListener('click', () => {
    for (const l of LAYERS) vState.visible[l.id] = true;
    vState.hiddenParts.clear(); vState.ghostParts.clear(); syncLayerCheckboxes(); updateViewerSelectionUI(); needsRender = true;
  });
  document.getElementById('v-hide-part').addEventListener('click', () => {
    if (vState.selectedIdx < 0) return;
    vState.hiddenParts.add(vState.selectedIdx); vState.selectedIdx = -1; updateViewerSelectionUI(); needsRender = true;
  });
  document.getElementById('v-ghost-part').addEventListener('click', () => {
    if (vState.selectedIdx < 0) return;
    if (vState.ghostParts.has(vState.selectedIdx)) vState.ghostParts.delete(vState.selectedIdx); else vState.ghostParts.add(vState.selectedIdx);
    needsRender = true;
  });
  document.getElementById('v-isolate-part').addEventListener('click', () => {
    if (vState.selectedIdx < 0) return;
    vState.hiddenParts.clear();
    for (let i = 0; i < parts.length; i++) if (i !== vState.selectedIdx) vState.hiddenParts.add(i);
    updateViewerSelectionUI(); needsRender = true;
  });
  document.getElementById('v-unhide-all').addEventListener('click', () => {
    vState.hiddenParts.clear(); vState.ghostParts.clear(); updateViewerSelectionUI(); needsRender = true;
  });

  function updateMeasureUI() {
    const banner = document.getElementById('v-measure-banner'), body = document.getElementById('v-measure-body');
    if (vState.tool !== 'measure' && vState.measureA < 0) { banner.classList.add('hidden'); return; }
    banner.classList.remove('hidden');
    if (vState.measureA < 0) { body.innerHTML = '请点击模型选择 <strong>零件 A</strong>（青色）…'; return; }
    const pa = parts[vState.measureA];
    if (vState.measureB < 0) { body.innerHTML = `零件 A: ${shortName(pa.name)}<br/>请继续点击 <strong>零件 B</strong>（紫色）…`; return; }
    const pb = parts[vState.measureB];
    const ba = getViewerWorldBox(pa, true), bb = getViewerWorldBox(pb, true);
    const gx = Math.max(ba[0]-bb[3], bb[0]-ba[3]);
    const gy = Math.max(ba[1]-bb[4], bb[1]-ba[4]);
    const gz = Math.max(ba[2]-bb[5], bb[2]-ba[5]);
    const fmt = (ax, g) => g < -0.05 ? `<span style="color:var(--danger);">${ax} 重叠 ${Math.abs(g).toFixed(1)}mm</span>` : `${ax} 净距 ${Math.max(0,g).toFixed(1)}mm`;
    const clash3d = gx < -0.05 && gy < -0.05 && gz < -0.05;
    body.innerHTML = `<div>A: ${shortName(pa.name)}</div><div>B: ${shortName(pb.name)}</div>
      <div style="margin-top:4px;">${fmt('ΔX',gx)} · ${fmt('ΔY',gy)} · ${fmt('ΔZ',gz)}</div>
      <div style="margin-top:3px;font-weight:700;color:${clash3d ? 'var(--danger)' : 'var(--success)'};">${clash3d ? '⚠ 三轴同时重叠：发生实体干涉！' : '✓ 三维空间无重叠'}</div>`;
  }
  document.getElementById('v-clear-measure').addEventListener('click', () => { vState.measureA = -1; vState.measureB = -1; updateMeasureUI(); needsRender = true; });

  function updateViewerSelectionUI() {
    const info = document.getElementById('v-part-info'), card = document.getElementById('v-sel-card'), act = document.getElementById('v-sel-actions');
    document.getElementById('v-hidden-cnt').textContent = vState.hiddenParts.size;
    if (vState.selectedIdx < 0) {
      info.textContent = 'v2.3 原厂实模 751 件 · 点击 #1–#9 验收 · Alt+拖拉抽屉 · 双击聚焦';
      card.textContent = '尚未选中零件。点击 3D 模型任意构件查看 STEP 名称、实时坐标与尺寸，双击聚焦。';
      act.classList.add('disabled-area'); return;
    }
    act.classList.remove('disabled-area');
    const p = parts[vState.selectedIdx], bb = getViewerWorldBox(p, true);
    const sz = [bb[3]-bb[0], bb[4]-bb[1], bb[5]-bb[2]].map(v => v.toFixed(1));
    const layerLabel = (LAYERS.find(l => l.id === p.layer) || {}).label || p.layer;
    info.textContent = `${p.name}  |  ${sz[0]}×${sz[1]}×${sz[2]} mm`;
    card.innerHTML = `<div style="font-weight:700;color:var(--fg);">${p.name}</div>
      <div>所属图层：<strong style="color:var(--fg);">${layerLabel}</strong> · 教程步骤：<strong>${p.step}</strong></div>
      <div class="mono">尺寸：${sz[0]} × ${sz[1]} × ${sz[2]} mm</div>
      <div class="mono">X: ${bb[0].toFixed(1)}~${bb[3].toFixed(1)} | Y: ${bb[1].toFixed(1)}~${bb[4].toFixed(1)} | Z: ${bb[2].toFixed(1)}~${bb[5].toFixed(1)}</div>`;
  }

  // ==================== SHARED VIEW PRESETS, THEME & POINTER ====================
  const VIEW_PRESETS = {
    iso:    { yaw: -0.62, pitch: 0.28 },
    front:  { yaw: 0.0,   pitch: 0.03 },
    right:  { yaw: Math.PI / 2, pitch: 0.04 },
    rear:   { yaw: Math.PI, pitch: 0.05 },
    top:    { yaw: -0.01, pitch: 1.44 },
    bottom: { yaw: -0.55, pitch: -0.45 },
  };
  document.querySelectorAll('.ortho-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const p = VIEW_PRESETS[btn.dataset.view];
      flyTo({ target: app.cam.target, yaw: p.yaw, pitch: p.pitch, dist: app.cam.dist });
    });
  });
  document.getElementById('btn-theme').addEventListener('click', () => {
    const root = document.documentElement;
    const isLight = root.classList.contains('light') ||
      (!root.classList.contains('dark') && window.matchMedia('(prefers-color-scheme: light)').matches);
    root.classList.toggle('light', !isLight);
    root.classList.toggle('dark', isLight);
    document.getElementById('btn-theme').setAttribute('aria-pressed', String(!isLight));
    syncTheme();
  });

  let dragMode = null, dragDrawerKey = null, dragDrawerStartPull = 0;
  let lastX = 0, lastY = 0, downX = 0, downY = 0;
  canvas.addEventListener('contextmenu', e => e.preventDefault());
  canvas.addEventListener('pointerdown', e => {
    canvas.setPointerCapture(e.pointerId);
    app.cam.goal = null;
    downX = lastX = e.clientX; downY = lastY = e.clientY; dragDrawerKey = null;
    if (app.mode === 'viewer' && e.button === 0 && (vState.tool === 'pull' || e.altKey) && parts.length) {
      const hit = pickPartAt(e.clientX, e.clientY);
      if (hit >= 0 && parts[hit].vMove) {
        const mv = parts[hit].vMove;
        dragDrawerKey = mv.startsWith('lower') ? 'lower' : mv.startsWith('middle') ? 'middle' : 'basket';
        dragDrawerStartPull = vState.pull[dragDrawerKey];
        vState.animPlaying = false; syncViewerPlayBtn();
        dragMode = 'drawer'; return;
      }
    }
    dragMode = (e.button === 2 || e.button === 1 || e.shiftKey) ? 'pan' : 'orbit';
  });
  canvas.addEventListener('pointermove', e => {
    if (!dragMode) return;
    const dx = e.clientX - lastX, dy = e.clientY - lastY;
    lastX = e.clientX; lastY = e.clientY;
    if (dragMode === 'drawer' && dragDrawerKey) {
      const tdx = e.clientX - downX, tdy = e.clientY - downY;
      const sy = Math.sin(app.cam.yaw), cy = Math.cos(app.cam.yaw);
      const scale = Math.max(0.45, app.cam.dist * 0.00095);
      setViewerPull(dragDrawerKey, dragDrawerStartPull + (-tdx * sy + tdy * Math.max(0.35, cy)) * scale);
      return;
    }
    if (dragMode === 'orbit') {
      app.cam.yaw -= dx * 0.0068;
      app.cam.pitch = Math.max(-1.46, Math.min(1.46, app.cam.pitch + dy * 0.0068));
    } else {
      const panScale = app.cam.dist * 0.00115;
      const cy = Math.cos(app.cam.yaw), sy = Math.sin(app.cam.yaw);
      const sp = Math.sin(app.cam.pitch), cp = Math.cos(app.cam.pitch);
      app.cam.target[0] += (-dx * cy + dy * sy * sp) * panScale;
      app.cam.target[1] += (-dx * sy - dy * cy * sp) * panScale;
      app.cam.target[2] += (dy * cp) * panScale;
    }
    needsRender = true;
  });
  canvas.addEventListener('pointerup', e => {
    const moved = Math.hypot(e.clientX - downX, e.clientY - downY);
    const wasMode = dragMode;
    dragMode = null; dragDrawerKey = null;
    if (moved < 5 && e.button === 0 && parts.length && wasMode !== 'pan') {
      const idx = pickPartAt(e.clientX, e.clientY);
      if (app.mode === 'tutorial') {
        tState.selectedPart = idx;
        if (idx >= 0) {
          const p = parts[idx];
          const sz = [(p.bbox[3]-p.bbox[0]).toFixed(1), (p.bbox[4]-p.bbox[1]).toFixed(1), (p.bbox[5]-p.bbox[2]).toFixed(1)];
          document.getElementById('part-readout').textContent = `[${p.step} · 子序${p.phase+1}] ${p.name} | ${sz[0]}×${sz[1]}×${sz[2]} mm`;
        } else {
          document.getElementById('part-readout').textContent = '左键旋转 · 右键/Shift 平移 · 滚轮缩放 · 点击 3D 零件查看型号与所在模块';
        }
      } else {
        if (vState.tool === 'measure') {
          if (idx >= 0) {
            if (vState.measureA < 0 || (vState.measureA >= 0 && vState.measureB >= 0)) { vState.measureA = idx; vState.measureB = -1; }
            else vState.measureB = idx;
            updateMeasureUI();
          }
        } else {
          vState.selectedIdx = idx; updateViewerSelectionUI();
        }
      }
      needsRender = true;
    }
  });
  canvas.addEventListener('dblclick', e => {
    if (app.mode !== 'viewer') return;
    const idx = pickPartAt(e.clientX, e.clientY);
    if (idx >= 0) {
      const bb = getViewerWorldBox(parts[idx], true);
      flyTo({
        target: [0.5*(bb[0]+bb[3]), 0.5*(bb[1]+bb[4]), 0.5*(bb[2]+bb[5])],
        yaw: app.cam.yaw, pitch: app.cam.pitch, dist: Math.max(220, Math.min(app.cam.dist, 680)),
      });
    }
  });
  canvas.addEventListener('wheel', e => {
    e.preventDefault(); app.cam.goal = null;
    app.cam.dist = Math.max(95, Math.min(6500, app.cam.dist * Math.exp(e.deltaY * 0.0012)));
    needsRender = true;
  }, { passive: false });
  window.addEventListener('resize', () => { needsRender = true; });
  window.addEventListener('keydown', e => {
    if (e.target && ['INPUT', 'TEXTAREA'].includes(e.target.tagName)) return;
    if (e.code === 'Space' && app.mode === 'tutorial') { e.preventDefault(); document.getElementById('btn-play').click(); }
    else if (e.key === 'ArrowRight' && e.altKey && app.mode === 'tutorial') loadStep(tState.stepIdx + 1, true);
    else if (e.key === 'ArrowLeft' && e.altKey && app.mode === 'tutorial') loadStep(tState.stepIdx - 1, true);
  });

  // ==================== MAIN ANIMATION LOOP ====================
  let lastTime = performance.now();
  function tick(now) {
    const dt = Math.min(0.05, (now - lastTime) / 1000);
    lastTime = now;

    if (app.mode === 'tutorial' && tState.playing) {
      const step = STEPS[tState.stepIdx];
      const totalDur = Math.max(3.6, step.phases.length * 2.1);
      tState.progress += (dt * tState.speed) / totalDur;
      if (tState.progress >= 1.0) { tState.progress = 1.0; tState.playing = false; syncPlayButton(); }
      syncPhaseUI(); needsRender = true;
    }

    if (app.mode === 'viewer' && vState.animPlaying && parts.length) {
      const prevClashes = vState.dynamicClashes.length;
      vState.animPhase += vState.animDir * 85 * dt;
      if (vState.animPhase >= 320) { vState.animPhase = 320; vState.animDir = -1; }
      if (vState.animPhase <= 0) { vState.animPhase = 0; vState.animDir = 1; }
      const v = Math.round(vState.animPhase);
      vState.pull.lower = v; vState.pull.middle = v; vState.pull.basket = v;
      for (const k of ['lower','middle','basket']) {
        document.getElementById('v-pull-' + k).value = v;
        document.getElementById('v-val-' + k).textContent = `${v} mm`;
      }
      computeDynamicClashes();
      if (vState.stopOnClash && vState.animDir > 0 && prevClashes === 0 && vState.dynamicClashes.length > 0) {
        vState.animPlaying = false; syncViewerPlayBtn(); focusOnClash(vState.dynamicClashes[0]);
      }
      if (vState.selectedIdx >= 0) updateViewerSelectionUI();
      if (vState.measureA >= 0 && vState.measureB >= 0) updateMeasureUI();
      needsRender = true;
    }

    if (app.cam.goal) {
      const g = app.cam.goal, c = app.cam, k = 1 - Math.exp(-8.5 * dt);
      let dyaw = g.yaw - c.yaw;
      while (dyaw > Math.PI) dyaw -= Math.PI * 2;
      while (dyaw < -Math.PI) dyaw += Math.PI * 2;
      c.yaw += dyaw * k; c.pitch += (g.pitch - c.pitch) * k; c.dist += (g.dist - c.dist) * k;
      for (let j = 0; j < 3; j++) c.target[j] += (g.target[j] - c.target[j]) * k;
      const err = Math.abs(dyaw) + Math.abs(g.pitch - c.pitch) + Math.abs(g.dist - c.dist)*0.002 +
        Math.hypot(g.target[0]-c.target[0], g.target[1]-c.target[1], g.target[2]-c.target[2])*0.002;
      if (err < 0.003) { c.yaw = g.yaw; c.pitch = g.pitch; c.dist = g.dist; c.target = g.target.slice(); app.cam.goal = null; }
      needsRender = true;
    }

    if (needsRender && parts.length) { needsRender = false; render(); }
    requestAnimationFrame(tick);
  }

  // ==================== BOOT ====================
  async function boot() {
    syncTheme();
    buildViewerPins();
    buildLayerCheckboxes();
    renderIssueCards();
    document.getElementById('load-status').textContent = '正在解压 751 个原厂 STEP 实体网格…';
    const { meta, buf, binBase } = await decodeBundle(MESH_B64);
    document.getElementById('load-status').textContent = `正在上传 ${meta.length} 个部件至 GPU…`;

    parts = meta.map(item => {
      const [name, mat, move, vMove, layer, tags, step, phase, vec, role, module, bbox, vOff, vCnt, iOff, tCnt, isU32] = item;
      const verts = new Int16Array(buf, binBase + vOff, vCnt * 3);
      const idxs = isU32 ? new Uint32Array(buf, binBase + iOff, tCnt * 3) : new Uint16Array(buf, binBase + iOff, tCnt * 3);

      const vao = gl.createVertexArray();
      gl.bindVertexArray(vao);
      const vbo = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, vbo);
      gl.bufferData(gl.ARRAY_BUFFER, verts, gl.STATIC_DRAW);
      gl.enableVertexAttribArray(locMain.aPos);
      gl.vertexAttribPointer(locMain.aPos, 3, gl.SHORT, false, 0, 0);

      const ebo = gl.createBuffer();
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ebo);
      gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, idxs, gl.STATIC_DRAW);
      gl.bindVertexArray(null);

      return {
        name, mat, move, vMove, layer, tags: new Set(tags),
        step, phase, vec, role, module, bbox,
        center: [(bbox[0]+bbox[3])*0.5, (bbox[1]+bbox[4])*0.5, (bbox[2]+bbox[5])*0.5],
        vao, idxCount: tCnt * 3, idxType: isU32 ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT,
      };
    });

    computeStaticClashes();
    computeDynamicClashes();
    syncViewerModeBtns();
    document.getElementById('loading').classList.add('hidden');
    loadStep(0, true);
    requestAnimationFrame(tick);
  }

  boot().catch(err => {
    document.getElementById('load-status').textContent = '加载失败：' + err.message;
    console.error(err);
  });
  </script>
</body>
</html>
"""


def main() -> None:
    raw_parts = json.loads(MESH_PATH.read_text(encoding="utf-8"))
    print(f"Loaded {len(raw_parts)} OEM mesh components from {MESH_PATH.name}")
    records, steps = build_part_assignments(raw_parts)
    print(f"Verified 100% part coverage: {len(records)}/{len(raw_parts)} parts across {len(steps)} modular steps")

    b64 = pack_bundle(raw_parts, records)
    steps_json = json.dumps(steps, ensure_ascii=False, separators=(",", ":"))
    html = HTML_TEMPLATE.replace("__MESH_B64__", b64).replace("__STEPS_JSON__", steps_json)

    OUT_WORKSPACE.parent.mkdir(parents=True, exist_ok=True)
    OUT_WORKSPACE.write_text(html, encoding="utf-8")
    print(f"Wrote {OUT_WORKSPACE} ({len(html)/1024/1024:.2f} MB)")
    if OUT_ARTIFACT is not None:
        OUT_ARTIFACT.parent.mkdir(parents=True, exist_ok=True)
        OUT_ARTIFACT.write_text(html, encoding="utf-8")
        print(f"Wrote {OUT_ARTIFACT} ({len(html)/1024/1024:.2f} MB)")


if __name__ == "__main__":
    main()
