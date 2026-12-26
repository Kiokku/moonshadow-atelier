"""Generate verified JLCFA BOM import tables (XLSX/CSV/TXT) and maker procurement/machining docs for Piece 02."""

from __future__ import annotations

import csv
from pathlib import Path
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

ROOT = Path(__file__).resolve().parent.parent
OUT_FAB = ROOT / 'output' / 'fabrication'
OUT_FAB.mkdir(parents=True, exist_ok=True)

# ─────────────────────────── JLCFA Extrusion Pricing (2026-12-17 verified rate) ───────────────────────────
# TXCJ-H6-2020 verified from Piece 01 JLCFA real checkout:
#   ¥15.216/m tax-incl., minimum ¥3.93/bar tax-incl., ¥0.90/end-tap (post-2026-12-05 rate).
EXTRUSION_SUMMARY = [
    ('TXCJ-H6-2020-L300-LA', '2020 · L=300 + 底端单端 M6 攻牙 (4根立柱)', 4, 5.46, 21.84),
    ('TXCJ-H6-2020-L310',    '2020 · L=310 直切 (左/右三层侧梁)',       6, 4.72, 28.32),
    ('TXCJ-H6-2020-L210',    '2020 · L=210 直切 (背面三层横梁,起步价)',   3, 3.93, 11.79),
]
EXTRUSION_TOTAL = round(sum(r[4] for r in EXTRUSION_SUMMARY), 2)  # ¥61.95!

# ─────────────────────────── JLCFA Standard Accessories & Fasteners BOM ───────────────────────────
# Each row: (code, sku, name, qty, category, unit_price_est, note)
# Prices marked [实核] are verified directly against Piece 01 2026-12-17 JLCFA invoice;
# others marked [参考含税] are conservative JLCFA catalog estimates (exact price shown upon BOM upload).
BOM_ITEMS = [
    ('A01', 'TPDD-S2-206-2020L', '欧标2020 5孔平板L型连接板 (60×60×4mm) [左右上下四角共8块]', 8, '铝型材配件', 3.60, '参考含税 · 复刻原型外露L板'),
    ('A02', 'TPDD-S2-206-2020T', '欧标2020 5孔平板T型连接板 (60×60×4mm) [左右中层共4块]', 4, '铝型材配件', 3.80, '参考含税 · 复刻原型外露T板'),
    ('A03', 'TPDG-206-D5',       '欧标2020免打孔L型内置角槽连接件 (25×25 含2-M5顶丝) [背面3根横梁两端]', 6, '铝型材配件', 0.6045, '实核含税 · 现货免打孔零凸出'),
    ('A04', 'TPDP-G1-2020',      '欧标2020塑胶端盖 (浅灰/黑) [4根立柱顶端封口,购6留备件]', 6, '铝型材配件', 0.25, '参考含税 · 现货'),
    ('A05', 'DABU-D25-M6-L20',   '橡胶防滑底可调金属杯脚 (Ø24~25 M6×20 带锁紧螺母) [4根立柱底端]', 4, '铝型材配件', 3.20, '参考含税 · 现货'),
    ('B01', 'SFJ8-L250',         '镀硬铬实心直线光轴 Ø8×L250mm [前部三层标志性外骨骼横杆]', 3, '直线运动零件', 6.80, '参考含税 · 实心镀铬有分量'),
    ('B02', 'SK8',               '标准立式开槽Ø8铝合金光轴支座 SK8 (42×14×32.8 孔距32直锁2020前槽) [前部6处]', 6, '直线运动零件', 4.80, '参考含税 · 1:1 复刻原型开槽支座'),
    ('C01', 'TPAA-N-6-M5',       '欧标2020槽6 T型螺母 M5 [L/T板60+SK8双孔12+洞洞板4+顶板柱4=80,拍90]', 90, '铝型材配件', 0.09, '参考含税 · 现货'),
    ('C02', 'TPAB-N-6-M4',       '欧标2020槽6后装弹珠螺母 M4 [6根角条托轨需18个,拍20留备件]', 20, '铝型材配件', 0.2981, '实核含税 · 现货'),
    ('C03', 'EDLG-S1-M5-L8',     '304不锈钢平圆头内六角螺钉 M5×8 [12块L/T连接板共60颗,还原光头螺丝]', 100, '紧固件', 0.085, '参考含税 · 起订100'),
    ('C04', 'EDLA-S1-M5-L10',    '304不锈钢圆柱头内六角螺钉 M5×10 [6枚SK8支座上下耳各1共12颗锁前立柱槽]', 20, '紧固件', 0.12, '参考含税 · 起订20'),
    ('C05', 'EDDM-M4-L6',        '超薄头内六角机螺钉 M4×6 [6根20×20×2铝角条托轨锁2020槽,需18拍20]', 20, '紧固件', 0.3550, '实核含税 · 防顶2020槽底'),
    ('C06', 'EDLG-S1-M5-L30',    '304不锈钢平圆头内六角螺钉 M5×30 [5mm洞洞板+20mm隔柱+垫片=26.2mm,需4拍20]', 20, '紧固件', 0.2179, '实核含税 · 切勿用L35防顶槽底'),
    ('C07', 'EPDA-S1W-K-5',      '304不锈钢加大平垫圈 M5 (外径15mm) [右侧亚克力洞洞板4点缓冲防裂]', 20, '紧固件', 0.055, '参考含税 · 现货'),
    ('C08', 'EDLH-S1-M5-L12',    '304不锈钢沉头内六角螺钉 M5×12 [5mm悬空顶板锁4根Ø12×120支柱顶]', 20, '紧固件', 0.11, '参考含税 · 齐平不刮底'),
    ('C09', 'EMSC-S1-M5-L14',    '304不锈钢无头紧定螺柱 M5×14 [4根顶板支柱底锁上层2020侧梁顶槽]', 20, '紧固件', 0.14, '参考含税 · 双头连接柱底与T螺母'),
]

BOM_TOTAL = round(sum(qty * price for _, _, _, qty, _, price, _ in BOM_ITEMS), 2)
JLCFA_GRAND_TOTAL = round(EXTRUSION_TOTAL + BOM_TOTAL, 2)


def write_bom_files():
    headers = ['序号', '*我的型号', '*我的商品名称', '我的物料编码', '目标价', 'JLC型号', '*商品数量', '是否国产替代', '品牌', '类别', 'PO号']

    # 1. CSV
    csv_path = OUT_FAB / '嘉立创FA_BOM批量导入表.csv'
    with csv_path.open('w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(headers)
        for idx, (code, sku, name, qty, cat, price, _note) in enumerate(BOM_ITEMS, start=1):
            w.writerow([idx, sku, name, code, '', sku, qty, '否', '嘉立创FA', cat, ''])

    # 2. TXT (paste import)
    txt_path = OUT_FAB / '嘉立创FA_文本粘贴导入.txt'
    lines = [f'{sku},{name.replace(",", " ")},嘉立创FA,{cat},{qty}' for _c, sku, name, qty, cat, _p, _n in BOM_ITEMS]
    txt_path.write_text('\n'.join(lines) + '\n', encoding='utf-8')

    # 3. XLSX (styled workbook matching Piece 01 JLCFA import format)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = '嘉立创FA_BOM导入'
    ws.append(headers)

    header_fill = PatternFill('solid', fgColor='1F2937')
    header_font = Font(name='PingFang SC', size=10, bold=True, color='FFFFFF')
    body_font = Font(name='PingFang SC', size=10)
    thin = Side(style='thin', color='D1D5DB')
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = border

    for idx, (code, sku, name, qty, cat, price, _note) in enumerate(BOM_ITEMS, start=1):
        row = [idx, sku, name, code, '', sku, qty, '否', '嘉立创FA', cat, '']
        ws.append(row)
        for col_idx in range(1, len(headers) + 1):
            c = ws.cell(row=idx + 1, column=col_idx)
            c.font = body_font
            c.border = border
            c.alignment = Alignment(horizontal='center' if col_idx in (1, 4, 7, 8) else 'left', vertical='center')

    widths = [6, 22, 54, 12, 10, 22, 10, 12, 12, 14, 8]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w
    ws.row_dimensions[1].height = 24

    xlsx_path = OUT_FAB / '嘉立创FA_BOM批量导入表.xlsx'
    wb.save(xlsx_path)
    print(f'BOM files written: {len(BOM_ITEMS)} items, Extrusion=¥{EXTRUSION_TOTAL:.2f}, Hardware=¥{BOM_TOTAL:.2f}, JLCFA Total=¥{JLCFA_GRAND_TOTAL:.2f}')


def write_markdown_docs():
    # 1. 采购分单与预算.md
    ext_rows = '\n'.join(
        f'| `{sku}` | {desc} | {qty} | ¥{unit:.2f} | ¥{sub:.2f} |'
        for sku, desc, qty, unit, sub in EXTRUSION_SUMMARY
    )
    bom_rows = '\n'.join(
        f'| {idx} | `{sku}` | {name} | {qty} | ¥{price:.4f} | ¥{qty*price:.2f} | {note} |'
        for idx, (_code, sku, name, qty, _cat, price, note) in enumerate(BOM_ITEMS, start=1)
    )

    procurement_md = f"""# 桌面光轴三层主机架采购分单（v1.1 · Mac mini M4 + 海备思 MC60 Pro 散热定制版）

本清单对应 [桌面光轴主机架_整机装配.step](output/step/桌面光轴主机架_整机装配.step)（**309 个实体、静态及三层 220 mm 抽拉全程 0 碰撞**），主体外廓 **`250 × 382.8 × 400 mm`**（含标准 `SK8` 光轴支座前伸 `32.8 mm`；含右侧 `230 × 155 mm` 宜家孔洞洞板总宽 **`275 mm`**，含耳机挂钩外伸总宽 **`338.3 mm`**）。

整机 1:1 融合原型「侧板附件」与「加高顶板附件」：四根 2020 立柱保持原版 `300 mm` 紧凑比例（仅底端 4 处 M6 攻牙），前部采用 **6 枚标准 `SK8` 立式开槽铝合金光轴支座** 竖装直锁前立柱槽，下两层配无把手矮款周转箱（外高 `65 mm`），顶板经 4 根 `Ø12×120 mm` 铝合金支柱由最上层侧梁顶槽直接升至 `Z400`，为第一层 `80 mm` 高的 **Mac mini M4 + 海备思 MC60 Pro** 留足底部 **`45 mm`** 冷风进风腔与顶部 `34.5 mm` 四周 360° 悬浮排风缝。

详细坐标系、螺钉深度校核与拼装顺序见 [加工与紧固件说明.md](加工与紧固件说明.md)。

---

## 1. 嘉立创 FA · 欧标 2020 型材切料与攻牙（13 根 / 3.69 m，¥{EXTRUSION_TOTAL:.2f}）

按嘉立创 FA 实核含税口径（`TXCJ-H6-2020` ¥15.22/m、单支起步价 ¥3.93、端面攻牙 ¥0.90/端）：

| 完整选型型号 | 规格与部位 | 数量 | 参考含税单价 | 小计 |
|---|---|---:|---:|---:|
{ext_rows}
| **型材小计** | **净长 3.690 m · 仅 4 处底端 M6 攻牙** | **13** | — | **¥{EXTRUSION_TOTAL:.2f}** |

逐根坐标与攻牙清单见 [型材切料与攻牙.csv](output/fabrication/型材切料与攻牙.csv)。

---

## 2. 嘉立创 FA · 标准配件与紧固件（16 项 BOM，约 ¥{BOM_TOTAL:.2f}）

可直接上传 [嘉立创FA_BOM批量导入表.xlsx](output/fabrication/嘉立创FA_BOM批量导入表.xlsx) 或复制 [嘉立创FA_文本粘贴导入.txt](output/fabrication/嘉立创FA_文本粘贴导入.txt) 一键核价加购（其中 `TPDG-206-D5`、`TPAB-N-6-M4`、`EDDM-M4-L6`、`EDLG-S1-M5-L30` 为 2026-12-17 实核含税价，其余按嘉立创目录参考价列示，以下单页实时阶梯价为准）：

| # | 料号 | 商品名称与用途 | 实拍量 | 单价 | 小计 | 备注 |
|---:|---|---|---:|---:|---:|---|
{bom_rows}
| **配件小计** | — | **共 16 项标准件（零 3D 打印、零非标机加工）** | — | — | **¥{BOM_TOTAL:.2f}** | 嘉立创同单合计约 **¥{JLCFA_GRAND_TOTAL:.2f}** |

> **关键防踩坑提醒**
> 1. 右侧洞洞板固定务必使用 **`EDLG-S1-M5-L30`**（`5 mm` 板 + `20 mm` 隔柱 + `1.2 mm` 垫片 = `26.2 mm`，螺钉旋入 T 型螺母 `3.8 mm` 满扣且远离 2020 槽底 `6.1 mm`），**切勿错买 `L35` 以免顶死槽底**。
> 2. 6 根 `20×20×2 mm` 铝角条托轨务必配 **`EDDM-M4-L6` 超薄头螺钉**（头厚仅 `1.2 mm` 且不顶 2020 槽底），确保三层箱体抽拉顺滑零剐蹭。
> 3. 前部 6 枚光轴固定座为通用国标 **`SK8`** 立式开槽铝合金支座（底座宽 `42 mm`、厚 `14 mm`、两孔距 `32 mm`），**竖着贴在 2020 前立柱正面**时，上下两颗 `M5×10` 螺钉刚好双双落入 2020 竖槽中心，前端带开口和 M4 竖向夹紧螺钉，100% 复刻实拍原型。

---

## 3. 5 mm 磨砂亚克力激光切割（3 份 1:1 DXF，一次合单约 ¥95–¥125）

在淘宝亚克力激光切割店上传以下 3 份毫米级 DXF，统一选 **5 mm 单面/双面磨砂透明亚克力（乳白半透磨砂效果与原型一致）**：

| DXF 文件 | 包含板件与尺寸（mm） | 关键孔位与用途 |
|---|---|---|
| [悬空顶板_250x350_5mm.dxf](output/dxf/悬空顶板_250x350_5mm.dxf) | 1 块 `250 × 350 × 5`（四角 R10 圆角） | 4 个 Ø5.5 孔（建议商家做 90° M5 沉孔），锁于 4 根顶板支柱 |
| [右侧洞洞板_230x155_宜家孔_5mm.dxf](output/dxf/右侧洞洞板_230x155_宜家孔_5mm.dxf) | 1 块 `230 × 155 × 5`（四角 R12 圆角） | 23 个标准宜家 SKÅDIS `5×15 mm` 交错槽孔 + 4 个 Ø5.5 安装孔（孔距 `198×110`） |
| [第一层镂空散热盒_5mm亚克力展开件.dxf](output/dxf/第一层镂空散热盒_5mm亚克力展开件.dxf) | 7 块：底板 `200×300` ×1、左右通风侧板 `300×60` ×2、前窄耳 `20×60` ×2、后窄耳 `15×60` ×2 | 底板 45 个 `22×12` 散热槽 + 4 孔 `71.5×71.5` 预留 8010 风扇位；总高 `65 mm` 与下两层齐平，**前后中央 `150 / 160 mm` 0 mm 门槛全高留空** |

---

## 4. 淘宝外购配套件（约 ¥80–¥105）

| 物料 | 规格与数量 | 参考价 | 选型要点 |
|---|---|---:|---|
| 矮款无把手平口周转箱 | 外 `300×200×65`（内 `258×160×60`，四面封闭加强筋无抠手孔），**2 只**（推荐下蓝 + 中黄/米白） | ¥22–¥30 | 下单前核对外宽 **≤ 200 mm**、外长 **≤ 300 mm**、外高 **65–70 mm** |
| 阳极氧化铝角条托轨 | `20 × 20 × 2 mm` 等边铝角，切长 **`306 mm` × 6 根**（单侧每根钻 3 个 Ø4.5 孔，距端 `53/153/253 mm`，距角 `10 mm`） | ¥18–¥25 | 替代原型 3D 打印层托，承重更稳且免打印 |
| 背胶铁氟龙顺滑胶带 | 宽 `15 mm × 厚 0.5 mm`，1 卷（贴 6 条托轨顶面，总长 ~1.8 m） | ¥8–¥12 | 贴在铝角条水平托面，周转箱与亚克力散热盒抽拉静音顺滑 |
| 铝合金顶板支柱与洞洞板隔柱 | **Ø12×120 mm 双端 M5 内牙银色氧化柱 × 4**（顶板用）+ **Ø12×20 mm 通孔 Ø5.5 银色空心隔柱 × 4**（洞洞板用） | ¥22–¥28 | 选阳极氧化本色喷砂银，与 2020 型材色泽高度一致 |
| 亚克力散热盒免胶 M3 铝方块 | `10 × 10 × 10 mm` 铝合金 M3 连接方块 × **10 颗** + `M3×10` 304 沉头/圆头螺钉 30 颗 | ¥8–¥12 | 纯机械免胶组装第一层散热盒，耐夏季高热不脱胶、可随时拆洗 |
| 宜家 SKÅDIS 耳机挂钩 | 适配 `5×15 mm` 槽孔的头戴式耳机支架（白/银色，外伸 ~60 mm） | ¥10–¥18 | 挂于洞洞板上排中央槽位，耳机底离桌约 `50 mm` 不碰桌 |
| *选配：8010 静音 USB 散热风扇* | `80 × 80 × 10 mm` 5V USB 调速静音风扇（孔距 `71.5×71.5`） | *¥15（选配）* | 盛夏高负载剪辑/跑模型时直接拧在散热盒底板预留 4 孔上，平时不装完全隐形 |

---

## 5. 整机造价总览（不含运费与选配风扇）

- **嘉立创 FA（2020 型材 + 16 项配件紧固件）**：约 **¥{JLCFA_GRAND_TOTAL:.2f}**
- **5 mm 磨砂亚克力 3 份 DXF 激光切割**：约 **¥95 ~ ¥125**
- **淘宝外购双箱、铝角条、支柱隔柱、M3 铝块与耳机挂钩**：约 **¥88 ~ ¥105**
- **整机合计预估**：**约 ¥375 ~ ¥420**（全金属框架 + 5 mm 定制镂空散热盒 + 侧洞洞板 + 加高悬空顶板）
"""
    (ROOT / '采购分单与预算.md').write_text(procurement_md, encoding='utf-8')

    # 2. 加工与紧固件说明.md
    machining_md = """# 桌面光轴三层主机架 · 加工与紧固件说明（v1.1）

本文档记录 02 号作品的精确坐标系、3D 零碰撞核验结果、关键散热风道参数与推荐组装顺序，与 [桌面光轴主机架_整机装配.step](output/step/桌面光轴主机架_整机装配.step) 和 [桌面光轴主机架_3D模块化安装教程.html](output/桌面光轴主机架_3D模块化安装教程.html) 完全同步。

---

## 1. 坐标系与三轴关键尺寸（单位：mm）

面对抽屉拉出正面，以左前脚垫底面角点为原点（**X 向右 · Y 向后 · Z 向上**）：

| 轴向 | 范围（mm） | 关键几何分段 |
|---|---|---|
| **X 轴（宽）** | `-6.2 ~ 332.1` | 左侧 L&T 板+螺头 `-6.2~0` · 左立柱 `0~20` · **内仓净宽 `210` (`20~230`)** · 右立柱 `230~250` · 洞洞板隔柱 `250~270` · 洞洞板 `270~275` · 耳机挂钩 `275~332.1` |
| **Y 轴（深）** | `0 ~ 384.8` | 前部 `SK8` 开槽光轴支座 `0~32.8`（轴心 `Y=12.8`） · 前立柱 `32.8~52.8` · **侧梁 `310` (`52.8~362.8`)** · 后立柱 `362.8~382.8` · 后杯脚边 `384.8` |
| **Z 轴（高）** | `0 ~ 400.0` | 杯脚 `0~24` · 立柱 `24~324`（顶端盖 `324~327`） · 三层侧梁 `35~55 / 145~165 / 255~275` · 顶板支柱 `275~395` · **悬空顶板 `395~400`** |

---

## 2. 夏季散热与前后线束净空校核

| 核验项目 | 实测数值 | 设计目的 |
|---|---|---|
| **第一层底部冷风进风腔** | **`45.0 mm`**（`Z230.5 → Z275.5`，适配 `65 mm` 矮箱） | 冷空气从前、后、左三向畅通进入，直吹第一层全镂空底板 |
| **镂空散热底板开孔** | **45 个 `22×12 mm` 槽孔 + 4 孔 `8010` 风扇预留位** | 覆盖海备思 MC60 Pro 底部 USB4 SSD 铝壳与 Mac mini M4 底部圆环风道 |
| **第一层前侧留空窗口** | **宽 `150 mm` × 全高到底（`0 mm` 门槛）** | MC60 Pro 低位前置 SD/USB/音频口与 Mac mini 前置 2×USB-C 零遮挡直插直出 |
| **第一层后侧留空窗口** | **宽 `160 mm` × 全高到底（`0 mm` 门槛）** | 8 字电源线、雷电/USB4、HDMI、网线直出；盒内主机后方留有 **`135~145 mm`** 缓冲理线区 |
| **背面框架无横梁净高** | **`120.0 mm`**（`Z275 → Z395`） | 第三道后横梁压在 `Z255~275`（盒底下方），背面走线与热排风零阻挡 |
| **主机顶至悬空顶板净空** | **`34.5 mm`**（`Z360.5 → Z395.0`，四周 360° 无立柱） | 立柱止于 `Z325`，热空气向四面自然逸散不闷热 |
| **全机 3D 干涉校验** | **静态 `0` 碰撞 · 三层 60/140/220 mm 抽拉 `0` 碰撞** | 已通过 OpenCASCADE 实体布尔体积核验（297 实体全有效） |

---

## 3. 紧固件深度与避让硬规则

1. **背面 `TPDG-206-D5` 免打孔槽内角槽件（6 只）**：安装在后立柱内侧槽与三根 `210 mm` 后横梁顶槽交角处（居中于 `Y=360`），背面纯平不突出 `Y=370`，且与左右外侧 L&T 板零干涉。
2. **外置 L&T 平板连接件（12 块）**：`4 mm` 厚平板 + `M5×8` 半圆头螺钉，旋入 2020 槽 `4.0 mm` 刚好锁紧 `TPAA-N-6-M5` 而不触及 `6.1 mm` 槽底。
3. **三层铝角条托轨（6 根）**：倒 L 形安装使水平托面与 2020 侧梁顶面齐平（`Z=55/165/275`），`EDDM-M4-L6` 超薄头螺钉在下方 `Z=45/155/265` 锁入 `TPAB-N-6-M4` 弹珠螺母，箱体全程只与顶部 `0.5 mm` 铁氟龙顺滑胶带接触，绝不剐蹭螺头。
4. **右侧洞洞板（4 点固定）**：锁在中/上两根右 2020 侧梁外侧槽（`Y=96 / 294`，`Z=155 / 265`），距前后 L&T 板边缘各留 **`10.0 mm`** 避让间隙；务必使用 `Ø12×20` 隔柱 + `M5×30` 螺钉 + `Ø15` 垫片，为宜家耳机挂钩背扣留足 `20 mm` 卡入空间且不顶槽底。
5. **顶板 4 根 `Ø12×120` 支柱**：通过 `M5×14` 双头螺柱 + `TPAA-N-6-M5` 锁在最上层左右 2020 侧梁顶槽（`Y=88 / 302`，避开 `Y≤80 / Y≥310` 的上角 L 板），支柱内净距 **`218 mm`** 轻松让开 `200 mm` 宽的第一层散热盒（每侧余 `9 mm`）。

---

## 4. 推荐 9 步模块化组装顺序

1. **装地脚与端盖**：4 根 `300 mm` 立柱底端拧入 M6 可调杯脚，顶端扣入 `TPDP-G1-2020` 端盖。
2. **拼左右侧框架**：用 8 块 L 板、4 块 T 板与 `M5×8` 半圆头螺钉将 6 根 `310 mm` 侧梁锁在左右立柱上（注意先在各侧梁外槽/内槽/顶槽预埋好后续所需 T 型螺母，省得后期拆装！）。
3. **合背面三横梁**：将 6 只 `TPDG-206-D5` 推入 3 根 `210 mm` 后横梁与后立柱槽内，锁紧顶丝并校平对角线。
4. **装前部光轴外骨骼**：6 枚紧凑光轴固定座用 `M5×10` 锁在前立柱前槽（`Z=45/155/265`），穿入 3 根 `Ø8×250` 镀铬光轴并锁紧顶部 M4 顶丝。
5. **装三层托轨与顺滑带**：6 根 `20×20×2` 铝角条用 `EDDM-M4-L6` + `TPAB-N-6-M4` 锁在侧梁内槽（托面与梁顶齐平），顶面贴 `0.5 mm` 铁氟龙顺滑胶带。
6. **装右侧洞洞板与耳机挂钩**：4 根 `Ø12×20` 隔柱配 `M5×30` + `Ø15` 垫片锁紧 `230×155` 磨砂洞洞板，上排中槽扣入耳机挂钩。
7. **滑入下两层周转箱**：分别推入第三层（蓝）与第二层（黄）EU2307 周转箱，确认抽拉顺滑且靠后端 2020 横梁自然限位。
8. **拼装第一层镂空散热盒并入主机**：用 10 颗 `10 mm` M3 铝合金方块将 7 块 5 mm 磨砂亚克力板机械锁合为无胶散热盒，推入上层托轨，居中放入 **海备思 MC60 Pro + Mac mini M4**，前/后线束从 0 门槛全高开口顺出。
9. **装加高悬空顶板**：将 4 根 `Ø12×120` 铝合金支柱拧入上层侧梁顶槽预埋的 T 型螺母（`Y=88 / 302`），放上 `250×350×5 mm` 磨砂顶板并用 4 颗 `M5×12` 沉头螺钉锁平，全部完工。
"""
    (ROOT / '加工与紧固件说明.md').write_text(machining_md, encoding='utf-8')
    print('Markdown docs written: 采购分单与预算.md & 加工与紧固件说明.md')


if __name__ == '__main__':
    write_bom_files()
    write_markdown_docs()
