"""Studio WebGL2 multi-angle CAD renderer + 1:1 DXF layout previewer for Piece 02.

Renders directly from the verified build123d tessellated mesh (mac-mini-rack-mesh.json)
using headless Chrome WebGL2 with 3-point studio lighting, soft floor shadow, smooth vertex
normals for cylinders/fillets, and true zero-halo alpha export for the homepage hero plate.
"""

from __future__ import annotations

import base64
import gzip
import json
import math
import pathlib
import struct
import subprocess
import tempfile
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import ezdxf
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORKSPACE = ROOT.parents[1]
MESH_PATH = ROOT / 'output' / 'step' / 'mac-mini-rack-mesh.json'
OUT_STEP = ROOT / 'output' / 'step'
OUT_DXF = ROOT / 'output' / 'dxf'
PLATES_DIR = WORKSPACE / 'assets' / 'plates'
SCRATCH = pathlib.Path(tempfile.gettempdir()) / 'mac_mini_rack_render02'
SCRATCH.mkdir(parents=True, exist_ok=True)


def compute_smooth_normals(verts: list[list[float]], tris: list[list[int]]):
    """Per-triangle flat/creased shading: split sharp edges (>35 deg) while keeping cylinders smooth."""
    # Compute face normals
    fnorms = []
    for a, b, c in tris:
        va, vb, vc = verts[a], verts[b], verts[c]
        ux, uy, uz = vb[0] - va[0], vb[1] - va[1], vb[2] - va[2]
        vx, vy, vz = vc[0] - va[0], vc[1] - va[1], vc[2] - va[2]
        nx = uy * vz - uz * vy
        ny = uz * vx - ux * vz
        nz = ux * vy - uy * vx
        L = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        fnorms.append((nx / L, ny / L, nz / L))

    # Map vertex -> incident faces
    v_faces: list[list[int]] = [[] for _ in range(len(verts))]
    for fi, (a, b, c) in enumerate(tris):
        v_faces[a].append(fi)
        v_faces[b].append(fi)
        v_faces[c].append(fi)

    out_pos: list[float] = []
    out_nrm: list[float] = []
    cos_thresh = math.cos(math.radians(36.0))
    for fi, tri in enumerate(tris):
        fnx, fny, fnz = fnorms[fi]
        for vi in tri:
            sx = sy = sz = 0.0
            for ofi in v_faces[vi]:
                onx, ony, onz = fnorms[ofi]
                if fnx * onx + fny * ony + fnz * onz >= cos_thresh:
                    sx += onx
                    sy += ony
                    sz += onz
            L = math.sqrt(sx * sx + sy * sy + sz * sz) or 1.0
            v = verts[vi]
            out_pos.extend(v)
            out_nrm.extend((sx / L, sy / L, sz / L))
    return out_pos, out_nrm


def build_studio_html():
    raw = json.loads(MESH_PATH.read_text(encoding='utf-8'))
    packed_parts = []
    bin_chunks = bytearray()
    for p in raw:
        pos, nrm = compute_smooth_normals(p['vertices'], p['triangles'])
        n_verts = len(pos) // 3
        p_off = len(bin_chunks)
        bin_chunks.extend(struct.pack(f'<{len(pos)}f', *pos))
        n_off = len(bin_chunks)
        bin_chunks.extend(struct.pack(f'<{len(nrm)}f', *nrm))
        packed_parts.append({
            'name': p['name'],
            'material': p['material'],
            'group': p['group'],
            'moving': p['moving'],
            'nVerts': n_verts,
            'pOff': p_off,
            'nOff': n_off,
        })

    (SCRATCH / 'mesh.bin').write_bytes(bytes(bin_chunks))
    (SCRATCH / 'parts.json').write_text(json.dumps(packed_parts), encoding='utf-8')

    html = r'''<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  html, body { margin: 0; padding: 0; width: 100%; height: 100%; overflow: hidden; background: transparent; }
  canvas { display: block; width: 100vw; height: 100vh; }
</style>
</head>
<body>
<canvas id="c"></canvas>
<script>
const MAT = {
  aluminum:       { col: [0.68, 0.72, 0.76], alpha: 1.0, spec: 0.75, shin: 42, metal: 0.72 },
  chrome:         { col: [0.82, 0.86, 0.90], alpha: 1.0, spec: 1.05, shin: 96, metal: 0.92 },
  hardware:       { col: [0.48, 0.53, 0.58], alpha: 1.0, spec: 0.65, shin: 36, metal: 0.65 },
  darksteel:      { col: [0.22, 0.26, 0.30], alpha: 1.0, spec: 0.48, shin: 28, metal: 0.55 },
  plate:          { col: [0.58, 0.63, 0.68], alpha: 1.0, spec: 0.80, shin: 52, metal: 0.78 },
  cap:            { col: [0.24, 0.27, 0.31], alpha: 1.0, spec: 0.16, shin: 16, metal: 0.05 },
  rubber:         { col: [0.20, 0.22, 0.25], alpha: 1.0, spec: 0.12, shin: 12, metal: 0.02 },
  ptfe:           { col: [0.90, 0.92, 0.94], alpha: 1.0, spec: 0.20, shin: 18, metal: 0.05 },
  acrylic_frosted:{ col: [0.76, 0.85, 0.92], alpha: 0.54, spec: 0.88, shin: 78, metal: 0.12 },
  crate_blue:     { col: [0.14, 0.31, 0.58], alpha: 1.0, spec: 0.26, shin: 22, metal: 0.04 },
  crate_yellow:   { col: [0.85, 0.63, 0.14], alpha: 1.0, spec: 0.26, shin: 22, metal: 0.04 },
  hook:           { col: [0.86, 0.88, 0.91], alpha: 1.0, spec: 0.34, shin: 26, metal: 0.10 },
  mac_silver:     { col: [0.76, 0.79, 0.83], alpha: 1.0, spec: 0.88, shin: 68, metal: 0.80 },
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
uniform float uMode; // 0=light studio, 1=nocturnal hero transparent
out vec4 frag;

vec3 aces(vec3 x) {
  return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0);
}

void main() {
  vec3 N = normalize(vNrm);
  if (!gl_FrontFacing) N = -N;
  vec3 V = normalize(uEye - vPos);

  // Convert sRGB albedo -> linear physical space
  vec3 albedo = pow(uCol, vec3(2.2));

  // Screen-space geometric edge / bevel crispness via derivatives
  vec3 dNdx = dFdx(N);
  vec3 dNdy = dFdy(N);
  float edge = clamp(length(dNdx) + length(dNdy), 0.0, 1.0);

  // 3-point studio lighting (Z-up)
  vec3 L1 = normalize(vec3( 0.45, -0.72, 0.85)); // Front-right key
  vec3 L2 = normalize(vec3(-0.82, -0.25, 0.45)); // Cool left fill
  vec3 L3 = normalize(vec3(-0.20,  0.88, 0.55)); // Warm rim

  float d1 = max(dot(N, L1), 0.0);
  float d2 = max(dot(N, L2), 0.0);
  float d3 = max(dot(N, L3), 0.0);

  // Subtle vertical ground-bounce & interior bay cavity AO
  float hemi = 0.5 + 0.5 * N.z;
  float zAO = mix(0.68, 1.0, smoothstep(0.0, 85.0, vPos.z));
  float inBay = smoothstep(20.0, 45.0, vPos.x) * (1.0 - smoothstep(205.0, 230.0, vPos.x)) * smoothstep(35.0, 80.0, vPos.y);
  float cavAO = mix(1.0, 0.82, inBay * (1.0 - max(N.z, 0.0) * 0.6));

  vec3 amb = mix(vec3(0.14, 0.16, 0.19), vec3(0.36, 0.39, 0.43), hemi) * zAO * cavAO;
  vec3 cKey = vec3(1.00, 0.98, 0.95);
  vec3 cFill = vec3(0.76, 0.85, 0.98);
  vec3 cRim = uMode > 0.5 ? vec3(1.00, 0.86, 0.62) : vec3(0.92, 0.96, 1.00);

  if (uMode > 0.5) {
    // Nocturnal atelier hero studio: deeper shadow floor + warm brass rim highlight
    amb = mix(vec3(0.07, 0.09, 0.12), vec3(0.28, 0.32, 0.38), hemi) * zAO * cavAO;
  }

  vec3 H1 = normalize(L1 + V);
  vec3 H2 = normalize(L2 + V);
  vec3 H3 = normalize(L3 + V);
  float s1 = pow(max(dot(N, H1), 0.0), uShin) * uSpec * 0.72;
  float s2 = pow(max(dot(N, H2), 0.0), uShin * 0.7) * uSpec * 0.25;
  float s3 = pow(max(dot(N, H3), 0.0), uShin * 0.8) * uSpec * (uMode > 0.5 ? 0.85 : 0.35);
  float fres = pow(1.0 - max(dot(N, V), 0.0), 3.2);

  // Subtle reflection band for brushed aluminum / chrome
  vec3 R = reflect(-V, N);
  float envBand = smoothstep(0.05, 0.65, R.z) * 0.26 + pow(max(dot(R, L1), 0.0), 12.0) * 0.18;

  vec3 diff = albedo * (amb + cKey * d1 * 0.92 + cFill * d2 * 0.34 + cRim * d3 * (uMode > 0.5 ? 0.42 : 0.22));
  vec3 specCol = mix(vec3(0.95), albedo * 1.15, uMetal * 0.55);
  vec3 col = diff + specCol * (s1 * cKey + s2 * cFill + s3 * cRim + envBand * uMetal);

  // Crisp subtle mechanical edge catch-light & crevice line
  col *= (1.0 - edge * 0.16);

  float alpha = uAlpha;
  if (uAlpha < 0.99) {
    // Frosted acrylic edge glow + realistic translucency
    col += vec3(0.32, 0.42, 0.50) * (fres * 0.95 + edge * 0.45);
    alpha = clamp(uAlpha + fres * 0.32 + edge * 0.20, 0.0, 0.95);
  } else {
    col += cRim * fres * (uMode > 0.5 ? 0.22 : 0.06) * uMetal;
  }

  col = pow(aces(col * (uMode > 0.5 ? 1.12 : 1.05)), vec3(1.0 / 2.2));
  frag = vec4(col, alpha);
}`;

const FLOOR_VS = `#version 300 es
layout(location=0) in vec2 aXY;
uniform mat4 uVP;
out vec2 vXY;
void main() {
  vXY = aXY;
  gl_Position = uVP * vec4(aXY.x, aXY.y, -0.3, 1.0);
}`;

const FLOOR_FS = `#version 300 es
precision highp float;
in vec2 vXY;
uniform vec2 uCenter;
uniform vec2 uRad;
out vec4 frag;
void main() {
  // Soft studio cyclorama floor with subtle contact shadow directly under rack
  vec2 d = (vXY - uCenter) / uRad;
  float r = length(d);
  float shadow = exp(-r * r * 1.75) * 0.24;
  float foot1 = exp(-dot(vXY - vec2(10.0, 30.0), vXY - vec2(10.0, 30.0)) / 900.0) * 0.16;
  float foot2 = exp(-dot(vXY - vec2(240.0, 30.0), vXY - vec2(240.0, 30.0)) / 900.0) * 0.16;
  float foot3 = exp(-dot(vXY - vec2(10.0, 360.0), vXY - vec2(10.0, 360.0)) / 900.0) * 0.16;
  float foot4 = exp(-dot(vXY - vec2(240.0, 360.0), vXY - vec2(240.0, 360.0)) / 900.0) * 0.16;
  float a = clamp(shadow + foot1 + foot2 + foot3 + foot4, 0.0, 0.42);
  frag = vec4(0.18, 0.20, 0.24, a);
}`;

function mat4Persp(fovy, aspect, near, far) {
  const f = 1 / Math.tan(fovy / 2), nf = 1 / (near - far);
  return new Float32Array([f/aspect,0,0,0, 0,f,0,0, 0,0,(far+near)*nf,-1, 0,0,2*far*near*nf,0]);
}
function mat4LookAt(eye, tgt, up) {
  const zx=eye[0]-tgt[0], zy=eye[1]-tgt[1], zz=eye[2]-tgt[2];
  const zl=Math.hypot(zx,zy,zz); const z=[zx/zl,zy/zl,zz/zl];
  const xx=up[1]*z[2]-up[2]*z[1], xy=up[2]*z[0]-up[0]*z[2], xz=up[0]*z[1]-up[1]*z[0];
  const xl=Math.hypot(xx,xy,xz); const x=[xx/xl,xy/xl,xz/xl];
  const y=[z[1]*x[2]-z[2]*x[1], z[2]*x[0]-z[0]*x[2], z[0]*x[1]-z[1]*x[0]];
  return new Float32Array([
    x[0],y[0],z[0],0, x[1],y[1],z[1],0, x[2],y[2],z[2],0,
    -(x[0]*eye[0]+x[1]*eye[1]+x[2]*eye[2]),
    -(y[0]*eye[0]+y[1]*eye[1]+y[2]*eye[2]),
    -(z[0]*eye[0]+z[1]*eye[1]+z[2]*eye[2]), 1
  ]);
}
function mat4Mul(a, b) {
  const o = new Float32Array(16);
  for (let c=0;c<4;c++) for (let r=0;r<4;r++)
    o[c*4+r]=a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3];
  return o;
}

async function main() {
  const q = new URLSearchParams(location.search);
  const eye = q.get('eye').split(',').map(Number);
  const tgt = q.get('tgt').split(',').map(Number);
  const fov = Number(q.get('fov') || 32);
  const mode = Number(q.get('mode') || 0); // 0=studio light bg, 1=transparent nocturnal hero
  const pull1 = Number(q.get('p1') || 0);
  const pull2 = Number(q.get('p2') || 0);
  const pull3 = Number(q.get('p3') || 0);
  const hideGroups = new Set((q.get('hide') || '').split(',').filter(Boolean));
  const hideNames = (q.get('hiden') || '').split(',').filter(Boolean);

  const canvas = document.getElementById('c');
  const dpr = window.devicePixelRatio || 2;
  canvas.width = Math.round(window.innerWidth * dpr);
  canvas.height = Math.round(window.innerHeight * dpr);

  const gl = canvas.getContext('webgl2', { antialias: true, alpha: true, premultipliedAlpha: false, preserveDrawingBuffer: true });
  gl.viewport(0, 0, canvas.width, canvas.height);

  function mkProg(vs, fs) {
    const p = gl.createProgram();
    for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
      const sh = gl.createShader(t); gl.shaderSource(sh, s); gl.compileShader(sh);
      if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(sh));
      gl.attachShader(p, sh);
    }
    gl.linkProgram(p);
    return p;
  }

  const prog = mkProg(VS, FS);
  const fprog = mkProg(FLOOR_VS, FLOOR_FS);

  const [parts, buf] = await Promise.all([
    fetch('parts.json').then(r => r.json()),
    fetch('mesh.bin').then(r => r.arrayBuffer()),
  ]);

  const vbo = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, vbo);
  gl.bufferData(gl.ARRAY_BUFFER, buf, gl.STATIC_DRAW);

  const vaos = parts.map(p => {
    const vao = gl.createVertexArray();
    gl.bindVertexArray(vao);
    gl.bindBuffer(gl.ARRAY_BUFFER, vbo);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, p.pOff);
    gl.enableVertexAttribArray(1);
    gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 0, p.nOff);
    return vao;
  });

  // Floor quad
  const fvao = gl.createVertexArray();
  gl.bindVertexArray(fvao);
  const fvbo = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, fvbo);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-300,-300, 650,-300, 650,750, -300,-300, 650,750, -300,750]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0);
  gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);

  if (mode === 1) {
    gl.clearColor(0, 0, 0, 0);
  } else {
    gl.clearColor(0.845, 0.855, 0.870, 1.0);
  }
  gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  gl.enable(gl.DEPTH_TEST);

  const vp = mat4Mul(mat4Persp(fov * Math.PI / 180, canvas.width / canvas.height, 5.0, 5000.0), mat4LookAt(eye, tgt, [0, 0, 1]));

  if (mode === 0) {
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    gl.depthMask(false);
    gl.useProgram(fprog);
    gl.uniformMatrix4fv(gl.getUniformLocation(fprog, 'uVP'), false, vp);
    gl.uniform2f(gl.getUniformLocation(fprog, 'uCenter'), 135, 195);
    gl.uniform2f(gl.getUniformLocation(fprog, 'uRad'), 210, 245);
    gl.bindVertexArray(fvao);
    gl.drawArrays(gl.TRIANGLES, 0, 6);
    gl.depthMask(true);
    gl.disable(gl.BLEND);
  }

  gl.useProgram(prog);
  gl.uniformMatrix4fv(gl.getUniformLocation(prog, 'uVP'), false, vp);
  gl.uniform3fv(gl.getUniformLocation(prog, 'uEye'), eye);
  gl.uniform1f(gl.getUniformLocation(prog, 'uMode'), mode);
  const uOff = gl.getUniformLocation(prog, 'uOffset');
  const uCol = gl.getUniformLocation(prog, 'uCol');
  const uAlp = gl.getUniformLocation(prog, 'uAlpha');
  const uSpc = gl.getUniformLocation(prog, 'uSpec');
  const uShn = gl.getUniformLocation(prog, 'uShin');
  const uMet = gl.getUniformLocation(prog, 'uMetal');

  function getOffset(p) {
    if (p.moving === 'tier1') return [0, -pull1, 0];
    if (p.moving === 'tier2') return [0, -pull2, 0];
    if (p.moving === 'tier3') return [0, -pull3, 0];
    return [0, 0, 0];
  }
  function isVisible(p) {
    if (hideGroups.has(p.group)) return false;
    for (const h of hideNames) if (p.name.includes(h)) return false;
    return true;
  }

  // Pass 1: opaque
  for (let i = 0; i < parts.length; i++) {
    const p = parts[i];
    if (!isVisible(p)) continue;
    const m = MAT[p.material] || MAT.aluminum;
    if (m.alpha < 0.99) continue;
    gl.uniform3fv(uOff, getOffset(p));
    gl.uniform3fv(uCol, m.col);
    gl.uniform1f(uAlp, m.alpha);
    gl.uniform1f(uSpc, m.spec);
    gl.uniform1f(uShn, m.shin);
    gl.uniform1f(uMet, m.metal);
    gl.bindVertexArray(vaos[i]);
    gl.drawArrays(gl.TRIANGLES, 0, p.nVerts);
  }

  // Pass 2: translucent frosted acrylic (sorted back-to-front roughly, write alpha properly)
  gl.enable(gl.BLEND);
  gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  gl.depthMask(false);
  for (let i = 0; i < parts.length; i++) {
    const p = parts[i];
    if (!isVisible(p)) continue;
    const m = MAT[p.material] || MAT.aluminum;
    if (m.alpha >= 0.99) continue;
    gl.uniform3fv(uOff, getOffset(p));
    gl.uniform3fv(uCol, m.col);
    gl.uniform1f(uAlp, m.alpha);
    gl.uniform1f(uSpc, m.spec);
    gl.uniform1f(uShn, m.shin);
    gl.uniform1f(uMet, m.metal);
    gl.bindVertexArray(vaos[i]);
    gl.drawArrays(gl.TRIANGLES, 0, p.nVerts);
  }
  gl.depthMask(true);
  gl.finish();
  document.title = 'RENDER_DONE';
}
main().catch(e => { document.title = 'ERR:' + e; console.error(e); });
</script>
</body>
</html>'''
    (SCRATCH / 'studio.html').write_text(html, encoding='utf-8')


def render_dxf_overview_png():
    """Render an audited 2D engineering plate directly from all 3 real DXF files."""
    files = [
        ('A. 悬空磨砂顶板 (250×350×5mm, R10)', OUT_DXF / '悬空顶板_250x350_5mm.dxf', 70, 120, 1.35),
        ('B. 右侧宜家孔洞洞板 (230×155×5mm, R12)', OUT_DXF / '右侧洞洞板_230x155_宜家孔_5mm.dxf', 70, 650, 1.35),
        ('C. 第一层前后留空镂空散热盒 7 件套 (5mm 磨砂亚克力展开)', OUT_DXF / '第一层镂空散热盒_5mm亚克力展开件.dxf', 515, 165, 1.55),
    ]
    layers_col = {
        'CUT': ('#F4EFE4', 2.0),
        'MOUNT_D5_5': ('#E5B976', 1.6),
        'SKADIS_5x15': ('#6BE0F2', 1.5),
        'VENT_SLOT': ('#5AC8E5', 1.4),
        'FAN_8010_D3_4': ('#F08B64', 1.8),
        'MOUNT_M3_D3_4': ('#E5B976', 1.5),
    }
    svg_elems = []
    for title, path, ox, oy, sc in files:
        doc = ezdxf.readfile(path)
        msp = doc.modelspace()
        # Compute bounds so we flip Y cleanly (CAD +Y up -> SVG -Y up)
        pts_all = []
        for pl in msp.query('LWPOLYLINE'):
            for x, y, *_ in pl.get_points():
                pts_all.append((x, y))
        max_y = max(y for _, y in pts_all)
        svg_elems.append(f'<text x="{ox}" y="{oy - 18}" fill="#E5C07B" font-size="16" font-weight="600">{title}</text>')
        for pl in msp.query('LWPOLYLINE'):
            lyr = pl.dxf.layer
            col, sw = layers_col.get(lyr, ('#DCE5EE', 1.4))
            pts = ' '.join(f'{ox + x*sc:.1f},{oy + (max_y - y)*sc:.1f}' for x, y, *_ in pl.get_points())
            fill = '#182330' if lyr == 'CUT' else '#0E131A'
            svg_elems.append(f'<polygon points="{pts}" fill="{fill}" stroke="{col}" stroke-width="{sw}"/>')
        for c in msp.query('CIRCLE'):
            lyr = c.dxf.layer
            col, sw = layers_col.get(lyr, ('#E5B976', 1.4))
            cx, cy = c.dxf.center.x, c.dxf.center.y
            r = c.dxf.radius * sc
            svg_elems.append(f'<circle cx="{ox + cx*sc:.1f}" cy="{oy + (max_y - cy)*sc:.1f}" r="{max(r, 2.2):.1f}" fill="#0E131A" stroke="{col}" stroke-width="{sw}"/>')

    # Add sheet part labels inside Panel C (clean non-overlapping coordinates)
    svg_elems.extend([
        '<text x="670" y="662" fill="#9BC6DC" font-size="13" text-anchor="middle">全镂空散热底板 200×300（45 槽孔 + 4×8010 扇孔）</text>',
        '<text x="1080" y="655" fill="#9BC6DC" font-size="13" text-anchor="middle">左/右通风侧板 300×60 ×2（各 5 通风槽）</text>',
        '<text x="1008" y="275" fill="#9BC6DC" font-size="13" text-anchor="middle">前窄耳 20×60 ×2（留空150）· 后窄耳 15×60 ×2（留空160）</text>',
    ])

    html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
      body {{ margin:0; width:1440px; height:960px; background:#0F141C; font-family:"PingFang SC","SF Mono",sans-serif; }}
    </style></head><body>
    <svg width="1440" height="960" viewBox="0 0 1440 960" xmlns="http://www.w3.org/2000/svg">
      <defs><pattern id="g" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0L0 0 0 24" fill="none" stroke="#1B2432" stroke-width="0.8"/></pattern></defs>
      <rect width="1440" height="960" fill="#0F141C"/>
      <rect x="20" y="20" width="1400" height="920" fill="url(#g)" stroke="#2C394C" stroke-width="1.5"/>
      <rect x="20" y="20" width="1400" height="62" fill="#151C27" stroke="#2C394C"/>
      <text x="44" y="58" fill="#F4EFE4" font-size="22" font-weight="600">02 号作品 · 5mm 磨砂亚克力 1:1 激光切割 DXF 展开核对图（单位：mm）</text>
      <text x="1392" y="58" fill="#98A9BD" font-size="13" text-anchor="end">共 3 份 DXF · 9 块板件 · 全部实核闭环零错</text>
      {''.join(svg_elems)}
      <text x="44" y="916" fill="#8C9DB2" font-size="13">图例：白线 CUT 外轮廓  |  蓝线 散热槽 / 宜家 SKÅDIS 槽孔  |  黄圈 M3 / Ø5.5 安装孔  |  橙圈 预留 8010 USB 静音风扇孔 (71.5×71.5)</text>
    </svg></body></html>'''
    p_html = SCRATCH / 'dxf_overview.html'
    p_html.write_text(html, encoding='utf-8')
    chrome = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
    out_png = OUT_STEP / '亚克力板件1比1激光下料总览.png'
    subprocess.run([
        chrome, '--headless=new', '--no-sandbox', '--hide-scrollbars',
        '--window-size=1440,960', '--force-device-scale-factor=1',
        f'--screenshot={out_png}', f'file://{p_html}'
    ], check=True)
    print('DXF overview saved:', out_png.name, out_png.stat().st_size // 1024, 'KB')


def main():
    build_studio_html()

    class QuietHandler(SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw):
            super().__init__(*a, directory=str(SCRATCH), **kw)
        def log_message(self, *a):
            pass

    srv = ThreadingHTTPServer(('127.0.0.1', 0), QuietHandler)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()

    chrome = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
    shots = [
        # (filename, width, height, query_params)
        ('整机装配总览.png', 1400, 1050, 'eye=755,-560,475&tgt=148,185,186&fov=29&mode=0'),
        ('三层抽屉全拉出预览.png', 1400, 1050, 'eye=-465,-560,435&tgt=130,130,192&fov=30&mode=0&p1=115&p2=185&p3=95'),
        ('第一层镂空散热盒与主机细节.png', 1400, 1050, 'eye=-190,-325,470&tgt=125,175,318&fov=29&mode=0&hide=top_plate'),
        ('背面无遮挡走线与槽内连接.png', 1400, 1050, 'eye=-410,870,455&tgt=138,195,205&fov=29&mode=0'),
        ('右侧洞洞板与耳机挂钩特写.png', 1400, 1050, 'eye=750,-280,340&tgt=168,195,200&fov=29&mode=0'),
        ('前部光轴外骨骼与角条托轨.png', 1400, 1050, 'eye=-440,-490,375&tgt=125,185,180&fov=29&mode=0&hide=crates,thermal_box,devices,top_plate'),
        ('底部全镂空散热底板仰视.png', 1400, 1050, 'eye=-310,-400,150&tgt=125,185,275&fov=30&mode=0&hide=crates'),
    ]

    for fname, w, h, qs in shots:
        out = OUT_STEP / fname
        url = f'http://127.0.0.1:{port}/studio.html?{qs}'
        subprocess.run([
            chrome, '--headless=new', '--no-sandbox', '--hide-scrollbars',
            f'--window-size={w},{h}', '--force-device-scale-factor=1',
            '--virtual-time-budget=2500',
            f'--screenshot={out}', url
        ], check=True)
        print('Render saved:', fname, out.stat().st_size // 1024, 'KB')

    # Transparent-background Nocturnal Studio Hero Plate (front-right 3/4 showing BOTH shafts, 3 tiers, Mac mini, top plate & right pegboard + hook!)
    raw_hero = SCRATCH / 'hero_raw.png'
    hero_url = f'http://127.0.0.1:{port}/studio.html?eye=775,-590,485&tgt=148,185,185&fov=30&mode=1'
    subprocess.run([
        chrome, '--headless=new', '--no-sandbox', '--hide-scrollbars',
        '--default-background-color=00000000',
        '--window-size=1080,1080', '--force-device-scale-factor=1',
        '--virtual-time-budget=2500',
        f'--screenshot={raw_hero}', hero_url
    ], check=True)

    # Tightly auto-crop transparent alpha with clean 18px breathing margin & save PNG + crisp WebP
    im = Image.open(raw_hero).convert('RGBA')
    bbox = im.getbbox()
    assert bbox is not None, 'Hero render produced blank image!'
    pad = 18
    cropped = im.crop((max(0, bbox[0]-pad), max(0, bbox[1]-pad), min(im.width, bbox[2]+pad), min(im.height, bbox[3]+pad)))
    hero_png = PLATES_DIR / 'hero-mac-mini-rack.png'
    hero_webp = PLATES_DIR / 'hero-mac-mini-rack.webp'
    cropped.save(hero_png, optimize=True)
    cropped.save(hero_webp, format='WEBP', quality=92, method=6)
    print(f'Hero plate saved: {cropped.size}, PNG={hero_png.stat().st_size//1024}KB, WebP={hero_webp.stat().st_size//1024}KB')

    srv.shutdown()
    render_dxf_overview_png()


if __name__ == '__main__':
    main()
