"""Generate a 100% offline, zero-CDN interactive 3D Modular Assembly Tutorial & STEP Viewer HTML for Piece 02.

Shares ONE gzipped Int16+Uint16 WebGL2 mesh payload (~400 KB) covering all 297 real build123d parts.
Two primary modes:
  1) 9-Step Modular 3D Assembly Tutorial (animated insertion vectors, camera fly-to, safety tips)
  2) Interactive 3D STEP Inspector (independent 3-tier drawer pull 0-220mm, exploded view,
     X/Y/Z live section clipping, layer toggles incl. Mac mini + MC60 Pro, click-to-inspect)
"""

from __future__ import annotations

import base64
import gzip
import json
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MESH_PATH = ROOT / 'output' / 'step' / 'mac-mini-rack-mesh.json'
OUT_HTML = ROOT / 'output' / '桌面光轴主机架_3D模块化安装教程.html'

STEPS = [
    {
        'id': 'S01', 'title': '1. 立柱、M6 可调杯脚与顶端盖',
        'cam': [620, -490, 390, 125, 195, 165],
        'summary': '4 根 300 mm 欧标 2020 立柱仅底端做 M6 攻牙（LA），旋入 4 枚防滑金属杯脚并扣上顶端盖，保留原版 325 mm 紧凑立柱高度。',
        'tip': '拧杯脚锁紧螺母时先统一预留底高 25 mm，全部合架后再微调桌面四角水平。',
        'partsNote': 'TXCJ-H6-2020 L300×4 · DABU-D25-M6-L20×4 · TPDP-G1-2020×4'
    },
    {
        'id': 'S02', 'title': '2. 两侧三层承重梁与 L&T 平板连接件',
        'cam': [-560, -420, 340, 125, 195, 175],
        'summary': '用 8 块 L 型与 4 块 T 型 4 mm 银色平板连接件（60 颗 M5×8 半圆头光头螺钉）锁紧 6 根 310 mm 侧梁，复刻标志性工业风立面。',
        'tip': '锁侧梁前务必先往侧梁内槽、顶槽、右外槽预埋好对应数量的 T 型螺母，避免后期返工拆装。',
        'partsNote': 'TXCJ-H6-2020 L310×6 · TPDD-L×8 · TPDD-T×4 · M5×8×60'
    },
    {
        'id': 'S03', 'title': '3. 背面三道横梁与槽内隐形角槽件',
        'cam': [-380, 820, 410, 125, 220, 185],
        'summary': '3 根 210 mm 后横梁经 6 只嘉立创原厂 TPDG-206-D5 槽内角槽件免打孔锁合，背面纯平不顶墙，同时做下两层周转箱的推入限位。',
        'tip': '最上层后横梁压在 Z=255~275（第一层盒底下方），确保背面 Z275~395 整整 120 mm 无横梁直出线束！',
        'partsNote': 'TXCJ-H6-2020 L210×3 · TPDG-206-D5 OEM×6'
    },
    {
        'id': 'S04', 'title': '4. 前部三根 Ø8 实心光轴与 SK8 开槽支座',
        'cam': [480, -520, 320, 125, 110, 165],
        'summary': '6 枚标准 SK8 立式开槽铝合金光轴支座（厚 14 mm × 高 42 mm）竖装锁在前立柱前槽（每枚双颗 M5×10），穿入 3 根 Ø8×250 镀硬铬光轴并锁紧前端 M4 开口夹紧螺钉。',
        'tip': 'SK8 孔距 32 mm 刚好双孔落入 2020 竖槽，底部 SK8 下沿与立柱底 Z=24 齐平，三层箱盒均越过光轴顺畅抽出。',
        'partsNote': 'SFJ8-L250 Ø8光轴×3 · SK8开槽支座×6 · M5×10×12 · M4×14×6'
    },
    {
        'id': 'S05', 'title': '5. 三层 20×20×2 铝角条托轨与铁氟龙带',
        'cam': [-410, -450, 350, 125, 195, 175],
        'summary': '6 根 306 mm 阳极氧化铝角条倒 L 形锁入三层侧梁内槽，水平托面与梁顶齐平，贴 0.5 mm 铁氟龙顺滑胶带替代 3D 打印滑轨。',
        'tip': '务必使用 EDDM-M4-L6 超薄头螺钉 + TPAB-N-6-M4 弹珠螺母，不顶 2020 槽底且完全藏在托面下方零剐蹭。',
        'partsNote': '20×20×2 铝角条 L306×6 · 铁氟龙带×6 · EDDM-M4-L6×18'
    },
    {
        'id': 'S06', 'title': '6. 右侧 230×155 宜家孔洞洞板与耳机挂钩',
        'cam': [740, -250, 330, 170, 195, 200],
        'summary': '5 mm 磨砂亚克力宜家 SKÅDIS 洞洞板经 4 根 Ø12×20 隔柱直锁右侧中/上两根侧梁外槽（孔距 198×110），扣入 60 mm 耳机挂钩。',
        'tip': '务必配 M5×30 螺钉 + Ø15 垫片（切勿用 L35 防顶槽底）；隔柱避开前后 L&T 板各留 10 mm，挂头戴耳机离桌约 50 mm。',
        'partsNote': '5mm 磨砂洞洞板×1 · Ø12×20 隔柱×4 · M5×30×4 · 耳机挂钩×1'
    },
    {
        'id': 'S07', 'title': '7. 下两层矮款无把手周转箱滑入',
        'cam': [580, -480, 360, 125, 175, 155],
        'summary': '推入第三层（深海蓝）与第二层（工业黄）矮款平口无把手周转箱（外 300×200×65 / 内 258×160×60），层间净高 90 mm、箱顶留 24.5 mm 宽裕手指抽拉空间。',
        'tip': '中层 65 mm 矮箱顶部距第一层镂空底板形成高达 45 mm 的底部冷风进风腔，夏季散热更通透。',
        'partsNote': '矮款无把手周转箱 300×200×65 ×2'
    },
    {
        'id': 'S08', 'title': '8. 第一层镂空散热盒与 Mac mini + MC60 Pro 入仓',
        'cam': [-230, -350, 465, 125, 175, 315],
        'summary': '10 颗 10 mm M3 铝方块纯机械免胶锁合 7 块 5 mm 磨砂亚克力板，底板 45 槽孔直对下方 35 mm 冷风腔，前后 0 mm 门槛留空直出线束。',
        'tip': '主机放置于盒内偏前 20 mm 处：前置 USB-C/SD 卡触手可及，后方留足 ~140 mm 缓冲空间走 8 字电源与雷电/HDMI 线。',
        'partsNote': '5mm 磨砂亚克力 7 件 · M3 铝方块×10 · Mac mini M4 + MC60 Pro'
    },
    {
        'id': 'S09', 'title': '9. 加高悬空磨砂顶板封顶（总高 400 mm）',
        'cam': [740, -540, 460, 145, 185, 200],
        'summary': '4 根 Ø12×120 铝合金支柱由上层侧梁顶槽（Y=88/302）升起至 Z395，沉头平锁 250×350×5 mm 磨砂亚克力顶板，整机完工。',
        'tip': '支柱避开上角 L 板且内距 218 mm 轻松让开散热盒；主机顶距顶板底余 34.5 mm 四周 360° 悬浮散热！',
        'partsNote': 'Ø12×120 双M5支柱×4 · 5mm 磨砂顶板 250×350×1 · M5×12沉头×4'
    },
]


def assign_step_and_vec(p: dict, bbox: list[float]) -> tuple[int, list[float]]:
    name = p['name']
    grp = p['group']
    cx = (bbox[0] + bbox[3]) * 0.5
    cy = (bbox[1] + bbox[4]) * 0.5
    cz = (bbox[2] + bbox[5]) * 0.5

    if grp == 'frame':
        if name.startswith(('P01', 'P02', 'P03', 'P04')):
            if '-FT' in name or '-FS' in name:
                return 0, [0, 0, -50]
            if '-CAP' in name:
                return 0, [0, 0, 55]
            return 0, [0, 0, 70]
        if name.startswith(('S0', 'PL-')):
            dx = -70 if cx < 125 else 70
            return 1, [dx, 0, 0]
        if name.startswith(('R0', 'J-R')):
            return 2, [0, 80, 0]
        return 1, [0, 0, 50]
    if grp == 'shafts':
        return 3, [0, -85, 0]
    if grp == 'rails':
        dx = -45 if cx < 125 else 45
        return 4, [dx, 0, 25]
    if grp == 'pegboard':
        return 5, [95, 0, 0]
    if grp == 'crates':
        return 6, [0, -180, 0]
    if grp == 'thermal_box':
        return 7, [0, -160, 25]
    if grp == 'devices':
        return 7, [0, 0, 95]
    if grp == 'top_plate':
        return 8, [0, 0, 110]
    return 8, [0, 0, 60]


def pack_payload(raw_parts: list[dict]):
    # Quantize vertices to Int16 (0.1 mm resolution -> 10x scale, max ±3276.7 mm) + Uint16 indices -> ultra-compact gzip!
    meta = []
    bin_buf = bytearray()
    for idx, p in enumerate(raw_parts):
        verts = p['vertices']
        tris = p['triangles']
        xs = [v[0] for v in verts]
        ys = [v[1] for v in verts]
        zs = [v[2] for v in verts]
        bbox = [round(min(xs), 1), round(min(ys), 1), round(min(zs), 1),
                round(max(xs), 1), round(max(ys), 1), round(max(zs), 1)]
        step_idx, ins_vec = assign_step_and_vec(p, bbox)

        qverts = []
        for x, y, z in verts:
            qverts.extend((int(round(x * 10)), int(round(y * 10)), int(round(z * 10))))
        flat_tris = []
        for a, b, c in tris:
            flat_tris.extend((a, b, c))

        v_off = len(bin_buf)
        bin_buf.extend(struct.pack(f'<{len(qverts)}h', *qverts))
        i_off = len(bin_buf)
        use_u32 = len(verts) > 65535
        bin_buf.extend(struct.pack(f'<{len(flat_tris)}{"I" if use_u32 else "H"}', *flat_tris))

        meta.append({
            'id': idx,
            'name': p['name'],
            'mat': p['material'],
            'grp': p['group'],
            'mv': p['moving'],
            'step': step_idx,
            'vec': ins_vec,
            'bb': bbox,
            'nv': len(verts),
            'ni': len(flat_tris),
            'u32': 1 if use_u32 else 0,
            'vo': v_off,
            'io': i_off,
        })

    gz = gzip.compress(bytes(bin_buf), compresslevel=9)
    b64 = base64.b64encode(gz).decode('ascii')
    return meta, b64, len(bin_buf), len(gz)


def build_html():
    raw_parts = json.loads(MESH_PATH.read_text(encoding='utf-8'))
    meta, b64, raw_bytes, gz_bytes = pack_payload(raw_parts)

    html = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>02 桌面光轴主机架 · 3D 模块化安装教程与 STEP 检查器</title>
<style>
  :root {
    --bg: #0f141c; --panel: #161d28; --panel2: #1c2533; --border: #2a3648;
    --ink: #ecf1f7; --muted: #8ea0b5; --accent: #d9b273; --cyan: #57cde3;
    --canvas-bg: #111722;
  }
  body.light {
    --bg: #eef1f5; --panel: #ffffff; --panel2: #f4f6f9; --border: #d5dde7;
    --ink: #1b2430; --muted: #5c6c80; --accent: #b07c2e; --cyan: #147f99;
    --canvas-bg: #dbe0e7;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { height: 100%; font-family: "PingFang SC", "Hiragino Sans GB", -apple-system, sans-serif; background: var(--bg); color: var(--ink); overflow: hidden; }
  .app { display: grid; grid-template-columns: 356px 1fr; height: 100vh; }
  .sidebar { background: var(--panel); border-right: 1px solid var(--border); display: flex; flex-direction: column; overflow: hidden; z-index: 2; }
  .brand { padding: 16px 18px 14px; border-bottom: 1px solid var(--border); }
  .brand h1 { font-size: 16px; font-weight: 600; letter-spacing: 0.3px; }
  .brand p { font-size: 12px; color: var(--muted); margin-top: 4px; font-family: "SF Mono", Menlo, monospace; }
  .mode-tabs { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; padding: 10px 14px; border-bottom: 1px solid var(--border); background: var(--panel2); }
  .mode-btn { padding: 8px 10px; border: 1px solid var(--border); border-radius: 6px; background: transparent; color: var(--muted); font-size: 12.5px; font-weight: 600; cursor: pointer; transition: 0.16s; }
  .mode-btn.active { background: var(--accent); color: #12161d; border-color: var(--accent); }
  .pane { flex: 1; overflow-y: auto; padding: 14px 16px; display: none; flex-direction: column; gap: 12px; }
  .pane.active { display: flex; }
  .card { background: var(--panel2); border: 1px solid var(--border); border-radius: 8px; padding: 12px 14px; }
  .card h3 { font-size: 12.5px; color: var(--accent); margin-bottom: 8px; letter-spacing: 0.4px; }
  .step-list { display: flex; flex-direction: column; gap: 5px; }
  .step-item { text-align: left; padding: 8px 10px; border-radius: 6px; border: 1px solid transparent; background: transparent; color: var(--ink); font-size: 12.5px; cursor: pointer; transition: 0.14s; }
  .step-item:hover { background: rgba(217,178,115,0.1); }
  .step-item.active { background: rgba(217,178,115,0.16); border-color: var(--accent); color: var(--accent); font-weight: 600; }
  .step-item.done { color: var(--muted); }
  .step-desc { font-size: 12.5px; line-height: 1.6; color: var(--ink); }
  .step-tip { margin-top: 8px; padding: 8px 10px; border-left: 3px solid var(--cyan); background: rgba(87,205,227,0.08); font-size: 12px; line-height: 1.55; color: var(--ink); border-radius: 0 5px 5px 0; }
  .step-parts { margin-top: 8px; font-size: 11px; color: var(--muted); font-family: "SF Mono", Menlo, monospace; }
  .nav-row { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 6px; margin-top: 10px; }
  .btn { padding: 7px 10px; border-radius: 6px; border: 1px solid var(--border); background: var(--panel); color: var(--ink); font-size: 12px; cursor: pointer; }
  .btn:hover { border-color: var(--accent); color: var(--accent); }
  .btn.primary { background: var(--accent); color: #12161d; border-color: var(--accent); font-weight: 600; }
  .slider-row { margin-bottom: 10px; }
  .slider-row:last-child { margin-bottom: 0; }
  .slider-head { display: flex; justify-content: space-between; font-size: 12px; margin-bottom: 4px; }
  .slider-head span:last-child { color: var(--accent); font-family: "SF Mono", Menlo, monospace; }
  input[type=range] { width: 100%; accent-color: var(--accent); cursor: pointer; }
  .layer-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
  .chk { display: flex; align-items: center; gap: 6px; font-size: 12px; cursor: pointer; padding: 5px 7px; border-radius: 5px; background: var(--panel); border: 1px solid var(--border); }
  .chk input { accent-color: var(--accent); }
  .viewport { position: relative; background: var(--canvas-bg); overflow: hidden; }
  canvas { width: 100%; height: 100%; display: block; cursor: grab; }
  canvas:active { cursor: grabbing; }
  .hud-top { position: absolute; top: 14px; right: 16px; display: flex; gap: 8px; flex-wrap: wrap; }
  .hud-pill { padding: 6px 11px; border-radius: 99px; background: rgba(20,27,37,0.82); color: #edf2f8; border: 1px solid rgba(255,255,255,0.14); font-size: 12px; cursor: pointer; backdrop-filter: blur(8px); }
  body.light .hud-pill { background: rgba(255,255,255,0.88); color: #1b2430; border-color: rgba(27,36,48,0.16); }
  .hud-pill:hover { border-color: var(--accent); }
  .hud-bottom { position: absolute; left: 16px; bottom: 14px; right: 16px; display: flex; justify-content: space-between; align-items: flex-end; pointer-events: none; gap: 12px; }
  .inspect-box { pointer-events: auto; max-width: 520px; padding: 9px 13px; border-radius: 8px; background: rgba(20,27,37,0.86); color: #edf2f8; border: 1px solid rgba(255,255,255,0.14); font-size: 12px; line-height: 1.5; backdrop-filter: blur(8px); }
  body.light .inspect-box { background: rgba(255,255,255,0.90); color: #1b2430; border-color: rgba(27,36,48,0.16); }
  .badge-ok { display: inline-block; padding: 2px 7px; border-radius: 4px; background: rgba(76, 195, 138, 0.18); color: #5bd9a0; font-size: 11px; font-weight: 600; }
  body.light .badge-ok { color: #167a4e; background: rgba(22, 122, 78, 0.12); }
  @media (max-width: 860px) {
    .app { grid-template-columns: 1fr; grid-template-rows: 52vh 48vh; }
    .sidebar { order: 2; border-right: none; border-top: 1px solid var(--border); }
  }
</style>
</head>
<body>
<div class="app">
  <aside class="sidebar">
    <div class="brand">
      <h1>02 桌面光轴三层主机架 · 3D 教程</h1>
      <p>250×382.8×400 mm · 309 实体 · 0 碰撞实核</p>
    </div>
    <div class="mode-tabs">
      <button class="mode-btn active" id="tab-tut">9 步安装教程</button>
      <button class="mode-btn" id="tab-view">3D 检查器 / 拉抽</button>
    </div>

    <div class="pane active" id="pane-tut">
      <div class="card">
        <h3 id="tut-title">1. 立柱、M6 可调杯脚与顶端盖</h3>
        <div class="step-desc" id="tut-desc"></div>
        <div class="step-tip" id="tut-tip"></div>
        <div class="step-parts" id="tut-parts"></div>
        <div class="slider-row" style="margin-top:10px">
          <div class="slider-head"><span>入位动画进度</span><span id="anim-val">100%</span></div>
          <input type="range" id="anim-slider" min="0" max="100" value="100">
        </div>
        <div class="nav-row">
          <button class="btn" id="btn-prev">← 上一步</button>
          <button class="btn primary" id="btn-replay">▶ 重播入位</button>
          <button class="btn" id="btn-next">下一步 →</button>
        </div>
      </div>
      <div class="card">
        <h3>全部 9 个装配阶段</h3>
        <div class="step-list" id="step-list"></div>
      </div>
    </div>

    <div class="pane" id="pane-view">
      <div class="card">
        <h3>三层独立抽拉测试（0 碰撞行程）</h3>
        <div class="slider-row">
          <div class="slider-head"><span>第一层 · 镂空散热盒 + 主机</span><span id="v-p1">0 mm</span></div>
          <input type="range" id="s-p1" min="0" max="220" value="0">
        </div>
        <div class="slider-row">
          <div class="slider-head"><span>第二层 · EU2307 工业黄箱</span><span id="v-p2">0 mm</span></div>
          <input type="range" id="s-p2" min="0" max="220" value="0">
        </div>
        <div class="slider-row">
          <div class="slider-head"><span>第三层 · EU2307 深海蓝箱</span><span id="v-p3">0 mm</span></div>
          <input type="range" id="s-p3" min="0" max="220" value="0">
        </div>
        <div class="nav-row" style="grid-template-columns:1fr 1fr">
          <button class="btn" id="btn-pull-demo">一键阶梯全拉</button>
          <button class="btn" id="btn-pull-reset">全部归位</button>
        </div>
      </div>

      <div class="card">
        <h3>爆炸视图与剖切检查</h3>
        <div class="slider-row">
          <div class="slider-head"><span>整机爆炸散开</span><span id="v-exp">0%</span></div>
          <input type="range" id="s-exp" min="0" max="100" value="0">
        </div>
        <div class="slider-row">
          <div class="slider-head"><span>Z 轴水平剖切（看风道）</span><span id="v-cz">405 mm</span></div>
          <input type="range" id="s-cz" min="20" max="405" value="405">
        </div>
        <div class="slider-row">
          <div class="slider-head"><span>X 轴纵剖切（看前后走线）</span><span id="v-cx">340 mm</span></div>
          <input type="range" id="s-cx" min="-10" max="340" value="340">
        </div>
      </div>

      <div class="card">
        <h3>子装配图层开关</h3>
        <div class="layer-grid" id="layer-grid"></div>
      </div>
    </div>
  </aside>

  <main class="viewport">
    <canvas id="gl"></canvas>
    <div class="hud-top">
      <button class="hud-pill" data-cam="iso">默认 3/4</button>
      <button class="hud-pill" data-cam="front">正视穿线</button>
      <button class="hud-pill" data-cam="rear">背面走线</button>
      <button class="hud-pill" data-cam="right">右侧洞洞板</button>
      <button class="hud-pill" data-cam="under">仰视散热底</button>
      <button class="hud-pill" id="btn-theme">☀ 亮/暗背景</button>
    </div>
    <div class="hud-bottom">
      <div class="inspect-box" id="inspect-box">
        <span class="badge-ok">静态 0 碰撞 · 220mm 抽拉 0 碰撞</span>
        <div style="margin-top:4px;color:var(--muted)" id="inspect-text">左键拖动旋转 · 右键/Shift 拖动平移 · 滚轮缩放 · 点击任意零件查看名称与坐标外廓</div>
      </div>
    </div>
  </main>
</div>

<script>
const STEPS = __STEPS_JSON__;
const META = __META_JSON__;
const BIN_B64 = "__BIN_B64__";

const LAYER_LABELS = {
  frame: '2020 主框架',
  shafts: '前部 Ø8 光轴',
  rails: '铝角条托轨',
  crates: '下两层周转箱',
  thermal_box: '第一层镂空盒',
  pegboard: '右侧洞洞板/挂钩',
  top_plate: '加高悬空顶板',
  devices: 'Mac mini + 拓展坞',
};

const MAT = {
  aluminum:       { col: [0.68, 0.72, 0.76], alpha: 1.0, spec: 0.75, shin: 42, metal: 0.72 },
  chrome:         { col: [0.84, 0.88, 0.92], alpha: 1.0, spec: 1.05, shin: 96, metal: 0.92 },
  hardware:       { col: [0.48, 0.53, 0.58], alpha: 1.0, spec: 0.65, shin: 36, metal: 0.65 },
  darksteel:      { col: [0.22, 0.26, 0.30], alpha: 1.0, spec: 0.48, shin: 28, metal: 0.55 },
  plate:          { col: [0.58, 0.63, 0.68], alpha: 1.0, spec: 0.80, shin: 52, metal: 0.78 },
  cap:            { col: [0.24, 0.27, 0.31], alpha: 1.0, spec: 0.16, shin: 16, metal: 0.05 },
  rubber:         { col: [0.20, 0.22, 0.25], alpha: 1.0, spec: 0.12, shin: 12, metal: 0.02 },
  ptfe:           { col: [0.90, 0.92, 0.94], alpha: 1.0, spec: 0.20, shin: 18, metal: 0.05 },
  acrylic_frosted:{ col: [0.76, 0.85, 0.92], alpha: 0.52, spec: 0.88, shin: 78, metal: 0.12 },
  crate_blue:     { col: [0.14, 0.31, 0.58], alpha: 1.0, spec: 0.26, shin: 22, metal: 0.04 },
  crate_yellow:   { col: [0.85, 0.63, 0.14], alpha: 1.0, spec: 0.26, shin: 22, metal: 0.04 },
  hook:           { col: [0.86, 0.88, 0.91], alpha: 1.0, spec: 0.34, shin: 26, metal: 0.10 },
  mac_silver:     { col: [0.78, 0.81, 0.85], alpha: 1.0, spec: 0.88, shin: 68, metal: 0.80 },
  mac_dark:       { col: [0.14, 0.16, 0.20], alpha: 1.0, spec: 0.22, shin: 18, metal: 0.12 },
  dock_silver:    { col: [0.58, 0.62, 0.67], alpha: 1.0, spec: 0.78, shin: 56, metal: 0.75 },
};

const VS = `#version 300 es
layout(location=0) in vec3 aPos;
layout(location=1) in vec3 aNrm;
uniform mat4 uVP;
uniform vec3 uOffset;
out vec3 vPos;
out vec3 vNrm;
void main() {
  vec3 wp = aPos + uOffset;
  vPos = wp;
  vNrm = aNrm;
  gl_Position = uVP * vec4(wp, 1.0);
}`;

const FS = `#version 300 es
precision highp float;
in vec3 vPos;
in vec3 vNrm;
uniform vec3 uEye;
uniform vec3 uCol;
uniform float uAlpha;
uniform float uSpec;
uniform float uShin;
uniform float uMetal;
uniform float uHighlight;
uniform vec2 uClipXZ;
out vec4 frag;
vec3 aces(vec3 x) { return clamp((x*(2.51*x+0.03))/(x*(2.43*x+0.59)+0.14), 0.0, 1.0); }
void main() {
  if (vPos.x > uClipXZ.x || vPos.z > uClipXZ.y) discard;
  vec3 N = normalize(vNrm);
  if (!gl_FrontFacing) N = -N;
  vec3 V = normalize(uEye - vPos);
  vec3 albedo = pow(uCol, vec3(2.2));
  float edge = clamp(length(dFdx(N)) + length(dFdy(N)), 0.0, 1.0);
  vec3 L1 = normalize(vec3(0.45, -0.72, 0.85));
  vec3 L2 = normalize(vec3(-0.82, -0.25, 0.45));
  vec3 L3 = normalize(vec3(-0.20, 0.88, 0.55));
  float hemi = 0.5 + 0.5 * N.z;
  vec3 amb = mix(vec3(0.14, 0.16, 0.20), vec3(0.36, 0.40, 0.45), hemi);
  vec3 diff = albedo * (amb + vec3(1.0,0.98,0.95)*max(dot(N,L1),0.0)*0.9 + vec3(0.76,0.85,0.98)*max(dot(N,L2),0.0)*0.34 + vec3(0.95,0.96,1.0)*max(dot(N,L3),0.0)*0.24);
  float s1 = pow(max(dot(N, normalize(L1+V)), 0.0), uShin) * uSpec * 0.68;
  float s2 = pow(max(dot(N, normalize(L2+V)), 0.0), uShin*0.7) * uSpec * 0.24;
  float fres = pow(1.0 - max(dot(N, V), 0.0), 3.0);
  vec3 col = diff + mix(vec3(0.95), albedo*1.15, uMetal*0.55)*(s1+s2);
  col *= (1.0 - edge * 0.16);
  if (uHighlight > 0.5) col = mix(col, vec3(0.95, 0.68, 0.25), 0.32);
  float a = uAlpha;
  if (uAlpha < 0.99) {
    col += vec3(0.32, 0.42, 0.50) * (fres * 0.9 + edge * 0.42);
    a = clamp(uAlpha + fres * 0.30 + edge * 0.18, 0.0, 0.94);
  }
  col = pow(aces(col * 1.06), vec3(1.0/2.2));
  frag = vec4(col, a);
}`;

const PICK_FS = `#version 300 es
precision highp float;
in vec3 vPos;
uniform vec2 uClipXZ;
uniform vec3 uPickCol;
out vec4 frag;
void main() {
  if (vPos.x > uClipXZ.x || vPos.z > uClipXZ.y) discard;
  frag = vec4(uPickCol, 1.0);
}`;

function mat4Persp(fovy, aspect, near, far) {
  const f = 1/Math.tan(fovy/2), nf = 1/(near-far);
  return new Float32Array([f/aspect,0,0,0, 0,f,0,0, 0,0,(far+near)*nf,-1, 0,0,2*far*near*nf,0]);
}
function mat4LookAt(eye, tgt, up) {
  const zx=eye[0]-tgt[0], zy=eye[1]-tgt[1], zz=eye[2]-tgt[2], zl=Math.hypot(zx,zy,zz)||1;
  const z=[zx/zl,zy/zl,zz/zl];
  const xx=up[1]*z[2]-up[2]*z[1], xy=up[2]*z[0]-up[0]*z[2], xz=up[0]*z[1]-up[1]*z[0], xl=Math.hypot(xx,xy,xz)||1;
  const x=[xx/xl,xy/xl,xz/xl], y=[z[1]*x[2]-z[2]*x[1], z[2]*x[0]-z[0]*x[2], z[0]*x[1]-z[1]*x[0]];
  return new Float32Array([
    x[0],y[0],z[0],0, x[1],y[1],z[1],0, x[2],y[2],z[2],0,
    -(x[0]*eye[0]+x[1]*eye[1]+x[2]*eye[2]), -(y[0]*eye[0]+y[1]*eye[1]+y[2]*eye[2]), -(z[0]*eye[0]+z[1]*eye[1]+z[2]*eye[2]), 1
  ]);
}
function mat4Mul(a, b) {
  const o = new Float32Array(16);
  for (let c=0;c<4;c++) for (let r=0;r<4;r++) o[c*4+r]=a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3];
  return o;
}

async function gunzipBase64(b64) {
  const bin = atob(b64);
  const bytes = new Uint8Array(bin.length);
  for (let i=0;i<bin.length;i++) bytes[i] = bin.charCodeAt(i);
  const ds = new DecompressionStream('gzip');
  const stream = new Blob([bytes]).stream().pipeThrough(ds);
  return await new Response(stream).arrayBuffer();
}

function buildCreasedBuffers(rawBuf, p) {
  const iv = new Int16Array(rawBuf, p.vo, p.nv * 3);
  const idx = p.u32 ? new Uint32Array(rawBuf, p.io, p.ni) : new Uint16Array(rawBuf, p.io, p.ni);
  const nTri = p.ni / 3;
  const pos = new Float32Array(p.ni * 3);
  const nrm = new Float32Array(p.ni * 3);
  for (let t = 0; t < nTri; t++) {
    const a = idx[t*3], b = idx[t*3+1], c = idx[t*3+2];
    const ax=iv[a*3]*0.1, ay=iv[a*3+1]*0.1, az=iv[a*3+2]*0.1;
    const bx=iv[b*3]*0.1, by=iv[b*3+1]*0.1, bz=iv[b*3+2]*0.1;
    const cx=iv[c*3]*0.1, cy=iv[c*3+1]*0.1, cz=iv[c*3+2]*0.1;
    const ux=bx-ax, uy=by-ay, uz=bz-az, vx=cx-ax, vy=cy-ay, vz=cz-az;
    let nx=uy*vz-uz*vy, ny=uz*vx-ux*vz, nz=ux*vy-uy*vx;
    const L = Math.hypot(nx,ny,nz) || 1;
    nx/=L; ny/=L; nz/=L;
    const base = t * 9;
    pos[base]=ax; pos[base+1]=ay; pos[base+2]=az;
    pos[base+3]=bx; pos[base+4]=by; pos[base+5]=bz;
    pos[base+6]=cx; pos[base+7]=cy; pos[base+8]=cz;
    for (let k=0;k<3;k++) { nrm[base+k*3]=nx; nrm[base+k*3+1]=ny; nrm[base+k*3+2]=nz; }
  }
  return { pos, nrm, count: p.ni };
}

(async function init() {
  const canvas = document.getElementById('gl');
  const gl = canvas.getContext('webgl2', { antialias: true, preserveDrawingBuffer: false });
  function mkProg(vs, fs) {
    const pr = gl.createProgram();
    for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
      const sh = gl.createShader(t); gl.shaderSource(sh, s); gl.compileShader(sh);
      if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(sh));
      gl.attachShader(pr, sh);
    }
    gl.linkProgram(pr); return pr;
  }
  const prog = mkProg(VS, FS);
  const pickProg = mkProg(VS, PICK_FS);

  const rawBuf = await gunzipBase64(BIN_B64);
  const meshes = META.map(p => {
    const g = buildCreasedBuffers(rawBuf, p);
    const vao = gl.createVertexArray();
    gl.bindVertexArray(vao);
    const bp = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, bp); gl.bufferData(gl.ARRAY_BUFFER, g.pos, gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0);
    const bn = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, bn); gl.bufferData(gl.ARRAY_BUFFER, g.nrm, gl.STATIC_DRAW);
    gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 0, 0);
    return { vao, count: g.count };
  });

  // State
  let mode = 'tut'; // 'tut' | 'view'
  let curStep = 8;  // Start at Step 9 (completed rack) so initial open immediately shows finished model!
  let animT = 1.0, animPlaying = false, animStart = 0;
  let pulls = { tier1: 0, tier2: 0, tier3: 0 };
  let explode = 0, clipX = 340, clipZ = 405;
  let selectedId = -1;
  const visibleLayers = Object.fromEntries(Object.keys(LAYER_LABELS).map(k => [k, true]));

  // Orbit camera (spherical around target)
  const cam = { yaw: -0.68, pitch: 0.42, dist: 960, tgt: [145, 185, 195] };
  let flyGoal = null;
  function getEye() {
    const cp = Math.cos(cam.pitch);
    return [
      cam.tgt[0] + cam.dist * cp * Math.sin(cam.yaw),
      cam.tgt[1] - cam.dist * cp * Math.cos(cam.yaw),
      cam.tgt[2] + cam.dist * Math.sin(cam.pitch),
    ];
  }
  function flyToCoords(arr) {
    const [ex, ey, ez, tx, ty, tz] = arr;
    const dx = ex - tx, dy = ey - ty, dz = ez - tz;
    const dist = Math.hypot(dx, dy, dz);
    const pitch = Math.asin(Math.max(-0.95, Math.min(0.95, dz / dist)));
    const yaw = Math.atan2(dx, -dy);
    flyGoal = { yaw, pitch, dist, tgt: [tx, ty, tz], t0: performance.now() };
  }

  // Build UI controls
  const stepList = document.getElementById('step-list');
  STEPS.forEach((s, i) => {
    const b = document.createElement('button');
    b.className = 'step-item';
    b.textContent = s.title;
    b.onclick = () => selectStep(i, true);
    stepList.appendChild(b);
  });

  const layerGrid = document.getElementById('layer-grid');
  Object.entries(LAYER_LABELS).forEach(([k, label]) => {
    const l = document.createElement('label');
    l.className = 'chk';
    l.innerHTML = `<input type="checkbox" checked data-l="${k}"><span>${label}</span>`;
    l.querySelector('input').onchange = e => { visibleLayers[k] = e.target.checked; };
    layerGrid.appendChild(l);
  });

  function selectStep(i, animate = true) {
    curStep = Math.max(0, Math.min(STEPS.length - 1, i));
    const s = STEPS[curStep];
    document.getElementById('tut-title').textContent = s.title;
    document.getElementById('tut-desc').textContent = s.summary;
    document.getElementById('tut-tip').textContent = '要点：' + s.tip;
    document.getElementById('tut-parts').textContent = s.partsNote;
    Array.from(stepList.children).forEach((el, idx) => {
      el.classList.toggle('active', idx === curStep);
      el.classList.toggle('done', idx < curStep);
    });
    flyToCoords(s.cam);
    if (animate) { animT = 0; animPlaying = true; animStart = performance.now(); }
    else { animT = 1; animPlaying = false; document.getElementById('anim-slider').value = 100; document.getElementById('anim-val').textContent = '100%'; }
  }

  document.getElementById('tab-tut').onclick = () => {
    mode = 'tut';
    document.getElementById('tab-tut').classList.add('active');
    document.getElementById('tab-view').classList.remove('active');
    document.getElementById('pane-tut').classList.add('active');
    document.getElementById('pane-view').classList.remove('active');
  };
  document.getElementById('tab-view').onclick = () => {
    mode = 'view';
    document.getElementById('tab-view').classList.add('active');
    document.getElementById('tab-tut').classList.remove('active');
    document.getElementById('pane-view').classList.add('active');
    document.getElementById('pane-tut').classList.remove('active');
  };
  document.getElementById('btn-prev').onclick = () => selectStep(curStep - 1, true);
  document.getElementById('btn-next').onclick = () => selectStep(curStep + 1, true);
  document.getElementById('btn-replay').onclick = () => { animT = 0; animPlaying = true; animStart = performance.now(); };
  document.getElementById('anim-slider').oninput = e => { animPlaying = false; animT = Number(e.target.value)/100; document.getElementById('anim-val').textContent = e.target.value + '%'; };

  function bindSlider(id, valId, unit, fn) {
    const el = document.getElementById(id);
    el.oninput = () => { const v = Number(el.value); document.getElementById(valId).textContent = v + unit; fn(v); };
  }
  bindSlider('s-p1', 'v-p1', ' mm', v => { pulls.tier1 = v; });
  bindSlider('s-p2', 'v-p2', ' mm', v => { pulls.tier2 = v; });
  bindSlider('s-p3', 'v-p3', ' mm', v => { pulls.tier3 = v; });
  bindSlider('s-exp', 'v-exp', '%', v => { explode = v / 100; });
  bindSlider('s-cz', 'v-cz', ' mm', v => { clipZ = v; });
  bindSlider('s-cx', 'v-cx', ' mm', v => { clipX = v; });

  document.getElementById('btn-pull-demo').onclick = () => {
    [['s-p1','v-p1','tier1',115],['s-p2','v-p2','tier2',185],['s-p3','v-p3','tier3',95]].forEach(([s,v,k,n]) => {
      document.getElementById(s).value = n; document.getElementById(v).textContent = n + ' mm'; pulls[k] = n;
    });
  };
  document.getElementById('btn-pull-reset').onclick = () => {
    [['s-p1','v-p1','tier1',0],['s-p2','v-p2','tier2',0],['s-p3','v-p3','tier3',0]].forEach(([s,v,k,n]) => {
      document.getElementById(s).value = 0; document.getElementById(v).textContent = '0 mm'; pulls[k] = 0;
    });
  };

  const PRESETS = {
    iso:   [740, -540, 460, 145, 185, 195],
    front: [125, -690, 220, 125, 185, 200],
    rear:  [-340, 820, 430, 135, 200, 210],
    right: [760, -240, 330, 165, 195, 205],
    under: [-280, -390, 135, 125, 185, 275],
  };
  document.querySelectorAll('[data-cam]').forEach(b => b.onclick = () => flyToCoords(PRESETS[b.dataset.cam]));
  document.getElementById('btn-theme').onclick = () => document.body.classList.toggle('light');

  // Pointer controls + click picking
  let drag = null, downPos = null;
  canvas.onpointerdown = e => {
    flyGoal = null;
    drag = { x: e.clientX, y: e.clientY, pan: e.button === 2 || e.shiftKey };
    downPos = [e.clientX, e.clientY];
    canvas.setPointerCapture(e.pointerId);
  };
  canvas.onpointermove = e => {
    if (!drag) return;
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    drag.x = e.clientX; drag.y = e.clientY;
    if (drag.pan) {
      const s = cam.dist * 0.0011;
      const cy = Math.cos(cam.yaw), sy = Math.sin(cam.yaw);
      cam.tgt[0] -= dx * cy * s; cam.tgt[1] -= dx * sy * s; cam.tgt[2] += dy * s;
    } else {
      cam.yaw -= dx * 0.0065;
      cam.pitch = Math.max(-1.25, Math.min(1.35, cam.pitch + dy * 0.0065));
    }
  };
  canvas.onpointerup = e => {
    if (downPos && Math.hypot(e.clientX - downPos[0], e.clientY - downPos[1]) < 4) pickAt(e.clientX, e.clientY);
    drag = null;
  };
  canvas.oncontextmenu = e => e.preventDefault();
  canvas.onwheel = e => { e.preventDefault(); flyGoal = null; cam.dist = Math.max(220, Math.min(2200, cam.dist * (1 + e.deltaY * 0.001))); };

  // Offscreen FBO for picking
  const pickFbo = gl.createFramebuffer(), pickTex = gl.createTexture(), pickRb = gl.createRenderbuffer();
  let pw = 0, ph = 0;
  function ensurePick(w, h) {
    if (pw === w && ph === h) return;
    pw = w; ph = h;
    gl.bindTexture(gl.TEXTURE_2D, pickTex);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
    gl.bindRenderbuffer(gl.RENDERBUFFER, pickRb);
    gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT16, w, h);
    gl.bindFramebuffer(gl.FRAMEBUFFER, pickFbo);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, pickTex, 0);
    gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, pickRb);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  }

  function partState(p) {
    if (mode === 'tut') {
      if (p.step > curStep) return null;
      if (p.step === curStep) {
        const u = 1 - Math.pow(1 - animT, 3);
        return { off: [p.vec[0]*(1-u), p.vec[1]*(1-u), p.vec[2]*(1-u)], hi: animT < 0.99 ? 1 : 0 };
      }
      return { off: [0, 0, 0], hi: 0 };
    }
    if (!visibleLayers[p.grp]) return null;
    const off = [0, 0, 0];
    if (p.mv && pulls[p.mv]) off[1] -= pulls[p.mv];
    if (explode > 0.001) {
      const cx = (p.bb[0]+p.bb[3])*0.5 - 125;
      const cy = (p.bb[1]+p.bb[4])*0.5 - 195;
      const cz = (p.bb[2]+p.bb[5])*0.5 - 190;
      off[0] += cx * explode * 0.65;
      off[1] += cy * explode * 0.55;
      off[2] += cz * explode * 0.65;
      if (p.grp === 'top_plate') off[2] += 95 * explode;
      if (p.grp === 'pegboard') off[0] += 95 * explode;
      if (p.grp === 'shafts') off[1] -= 75 * explode;
    }
    return { off, hi: p.id === selectedId ? 1 : 0 };
  }

  function pickAt(clientX, clientY) {
    const r = canvas.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.round(r.width * dpr), h = Math.round(r.height * dpr);
    ensurePick(w, h);
    gl.bindFramebuffer(gl.FRAMEBUFFER, pickFbo);
    gl.viewport(0, 0, w, h);
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST);
    gl.disable(gl.BLEND);
    const vp = mat4Mul(mat4Persp(30*Math.PI/180, w/h, 5, 5000), mat4LookAt(getEye(), cam.tgt, [0,0,1]));
    gl.useProgram(pickProg);
    gl.uniformMatrix4fv(gl.getUniformLocation(pickProg, 'uVP'), false, vp);
    gl.uniform2f(gl.getUniformLocation(pickProg, 'uClipXZ'), mode==='view'?clipX:999, mode==='view'?clipZ:999);
    const uOff = gl.getUniformLocation(pickProg, 'uOffset');
    const uCol = gl.getUniformLocation(pickProg, 'uPickCol');
    for (let i = 0; i < META.length; i++) {
      const st = partState(META[i]); if (!st) continue;
      const id = i + 1;
      gl.uniform3fv(uOff, st.off);
      gl.uniform3f(uCol, (id & 255)/255, ((id >> 8) & 255)/255, 0);
      gl.bindVertexArray(meshes[i].vao);
      gl.drawArrays(gl.TRIANGLES, 0, meshes[i].count);
    }
    const px = Math.round((clientX - r.left) * dpr);
    const py = h - 1 - Math.round((clientY - r.top) * dpr);
    const buf = new Uint8Array(4);
    gl.readPixels(px, py, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, buf);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    const hit = buf[0] + (buf[1] << 8) - 1;
    selectedId = (hit >= 0 && hit < META.length) ? hit : -1;
    const out = document.getElementById('inspect-text');
    if (selectedId >= 0) {
      const p = META[selectedId];
      const dx = (p.bb[3]-p.bb[0]).toFixed(1), dy = (p.bb[4]-p.bb[1]).toFixed(1), dz = (p.bb[5]-p.bb[2]).toFixed(1);
      out.innerHTML = `<strong style="color:var(--accent)">${p.name}</strong><br>外廓：${dx} × ${dy} × ${dz} mm · 坐标 X[${p.bb[0]}, ${p.bb[3]}] Y[${p.bb[1]}, ${p.bb[4]}] Z[${p.bb[2]}, ${p.bb[5]}]`;
    } else {
      out.textContent = '左键拖动旋转 · 右键/Shift 拖动平移 · 滚轮缩放 · 点击任意零件查看名称与坐标外廓';
    }
  }

  function frame(now) {
    if (animPlaying) {
      animT = Math.min(1, (now - animStart) / 900);
      const pct = Math.round(animT * 100);
      document.getElementById('anim-slider').value = pct;
      document.getElementById('anim-val').textContent = pct + '%';
      if (animT >= 1) animPlaying = false;
    }
    if (flyGoal) {
      const k = Math.min(1, (now - flyGoal.t0) / 480);
      const e = 1 - Math.pow(1 - k, 3);
      cam.yaw += (flyGoal.yaw - cam.yaw) * e * 0.28;
      cam.pitch += (flyGoal.pitch - cam.pitch) * e * 0.28;
      cam.dist += (flyGoal.dist - cam.dist) * e * 0.28;
      for (let i=0;i<3;i++) cam.tgt[i] += (flyGoal.tgt[i] - cam.tgt[i]) * e * 0.28;
      if (k >= 1) flyGoal = null;
    }

    const r = canvas.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.max(1, Math.round(r.width * dpr)), h = Math.max(1, Math.round(r.height * dpr));
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
    gl.viewport(0, 0, w, h);
    const isLight = document.body.classList.contains('light');
    if (isLight) gl.clearColor(0.855, 0.875, 0.902, 1); else gl.clearColor(0.067, 0.090, 0.133, 1);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST);

    const eye = getEye();
    const vp = mat4Mul(mat4Persp(30*Math.PI/180, w/h, 5, 5000), mat4LookAt(eye, cam.tgt, [0,0,1]));
    gl.useProgram(prog);
    gl.uniformMatrix4fv(gl.getUniformLocation(prog, 'uVP'), false, vp);
    gl.uniform3fv(gl.getUniformLocation(prog, 'uEye'), eye);
    gl.uniform2f(gl.getUniformLocation(prog, 'uClipXZ'), mode==='view'?clipX:999, mode==='view'?clipZ:999);
    const uOff = gl.getUniformLocation(prog, 'uOffset');
    const uCol = gl.getUniformLocation(prog, 'uCol');
    const uAlp = gl.getUniformLocation(prog, 'uAlpha');
    const uSpc = gl.getUniformLocation(prog, 'uSpec');
    const uShn = gl.getUniformLocation(prog, 'uShin');
    const uMet = gl.getUniformLocation(prog, 'uMetal');
    const uHi  = gl.getUniformLocation(prog, 'uHighlight');

    const drawPass = (trans) => {
      if (trans) { gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); }
      else { gl.disable(gl.BLEND); gl.depthMask(true); }
      for (let i = 0; i < META.length; i++) {
        const p = META[i];
        const m = MAT[p.mat] || MAT.aluminum;
        if ((m.alpha < 0.99) !== trans) continue;
        const st = partState(p); if (!st) continue;
        gl.uniform3fv(uOff, st.off);
        gl.uniform3fv(uCol, m.col);
        gl.uniform1f(uAlp, m.alpha);
        gl.uniform1f(uSpc, m.spec);
        gl.uniform1f(uShn, m.shin);
        gl.uniform1f(uMet, m.metal);
        gl.uniform1f(uHi, st.hi || (p.id === selectedId ? 1 : 0));
        gl.bindVertexArray(meshes[i].vao);
        gl.drawArrays(gl.TRIANGLES, 0, meshes[i].count);
      }
      if (trans) gl.depthMask(true);
    };
    drawPass(false);
    drawPass(true);
    requestAnimationFrame(frame);
  }

  selectStep(8, false);
  requestAnimationFrame(frame);
})();
</script>
</body>
</html>'''

    html = (html
            .replace('__STEPS_JSON__', json.dumps(STEPS, ensure_ascii=False))
            .replace('__META_JSON__', json.dumps(meta, ensure_ascii=False, separators=(',', ':')))
            .replace('__BIN_B64__', b64))
    OUT_HTML.write_text(html, encoding='utf-8')
    print(f'3D Tutorial HTML written: {OUT_HTML.name} ({OUT_HTML.stat().st_size/1024:.1f} KB, '
          f'raw={raw_bytes/1024:.0f} KB -> gz={gz_bytes/1024:.0f} KB, {len(meta)} parts)')


if __name__ == '__main__':
    build_html()
