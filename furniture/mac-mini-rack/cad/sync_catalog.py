"""Sync Piece 02 verified CAD/BOM/file metadata into workspace data/catalog.js."""

from __future__ import annotations

import csv
import json
import pathlib
import build_bom_and_docs as b2

ROOT = pathlib.Path(__file__).resolve().parent.parent
WS = ROOT.parents[1]
CAT_PATH = WS / 'data' / 'catalog.js'


def fsize(rel: str) -> str:
    sz = (WS / rel).stat().st_size
    if sz >= 1_000_000:
        return f'{sz / 1_000_000:.1f} MB'
    return f'{sz / 1024:.1f} KB'


def main():
    raw_js = CAT_PATH.read_text(encoding='utf-8')
    prefix = '// 作品清单、切料攻牙与嘉立创 BOM 数据\nwindow.ATELIER_CATALOG = '
    assert raw_js.startswith(prefix), 'Unexpected catalog.js header'
    data = json.loads(raw_js[len(prefix):].rstrip().rstrip(';'))

    cut_rows = []
    with (ROOT / 'output/fabrication/型材切料与攻牙.csv').open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            cut_rows.append({
                'id': r['编号'],
                'group': r['分组'],
                'purpose': r['用途'],
                'sku': r['型材料号'],
                'lengthMm': float(r['切长mm']) if '.' in r['切长mm'] and not r['切长mm'].endswith('.0') else int(float(r['切长mm'])),
                'axis': r['长度方向'],
                'startOp': r['起端'],
                'endOp': r['末端'],
                'sideOp': r['侧面加工'],
            })

    bom_rows = []
    for idx, (code, sku, name, qty, cat, unit_price, note) in enumerate(b2.BOM_ITEMS, start=1):
        bom_rows.append({
            'index': idx,
            'code': code,
            'sku': sku,
            'name': name,
            'qty': qty,
            'category': cat,
            'unitPrice': unit_price,
            'subtotal': round(qty * unit_price, 2),
            'leadTime': note,
        })

    p2 = {
        'id': 'mac-mini-rack',
        'number': '02',
        'status': 'production',
        'version': 'v1.1',
        'badge': '已完工 · v1.1',
        'title': '桌面光轴主机架',
        'subtitle': '2020 欧标型材、前部 Ø8 实心镀铬光轴配 SK8 立式开槽支座、第一层 Mac mini M4 + MC60 Pro 全镂空前后留空散热仓、右侧宜家孔洞洞板与加高悬空顶板',
        'basePath': 'furniture/mac-mini-rack',
        'heroPlate': 'assets/plates/hero-mac-mini-rack.png',
        'heroPlateWebp': 'assets/plates/hero-mac-mini-rack.webp',
        'heroPlateSize': [726, 858],
        'dimAnchors': {
            'fl': [0.1125, 0.8741],
            'fr': [0.5145, 0.993],
            'rr': [0.9283, 0.7774],
            'topY': 0.036,
            'topX': 0.983,
            'rightX': 0.99,
        },
        'tutorialUrl': 'furniture/mac-mini-rack/output/桌面光轴主机架_3D模块化安装教程.html',
        'envelopeMm': {
            'w': 250,
            'd': 382.8,
            'h': 400,
        },
        'summary': {
            'profileSystem': '2020 欧标 + Ø8 光轴',
            'profileBars': len(cut_rows),
            'profileMeters': '3.690 m (2020) + 0.750 m (Ø8 光轴)',
            'machiningOps': 4,
            'oemParts': 309,
            'oemFamilies': 16,
            'clashes': 0,
            'jlcfaTotal': f'¥{b2.JLCFA_GRAND_TOTAL:.2f}',
            'jlcfaTotalAlt': '含 5mm 亚克力与双箱全套预估 ¥375–420',
            'jlcfaDate': '2026-12-26 参考',
            'extrusionCost': f'¥{b2.EXTRUSION_TOTAL:.2f}',
            'hardwareCost': f'¥{b2.BOM_TOTAL:.2f}',
            'acrylicLabel': '5mm 磨砂亚克力 3 份 DXF（外发）',
            'acrylicCost': '约 ¥95–125',
            'stepShort': '22MB',
            'dxfMeta': '顶板 250×350 · 洞洞板 · 镂空盒',
        },
        'cautionHtml': '前部光轴采用 <strong>SK8 标准立式开槽支座</strong>（孔距 32 mm 竖锁前立柱槽，每枚 2×M5×10）；右侧 5 mm 磨砂洞洞板配 <strong>M5×30</strong>（勿买 L35）；三层铝角条托轨配 <strong>EDDM-M4-L6</strong> 超薄头螺钉。',
        'externalAlertHtml': '下两层选用<strong>外高 65 mm 无把手矮款平口周转箱</strong>（内 258×160×60），使第一层底部形成高达 45 mm 的冷风进风腔；右侧洞洞板配 Ø12×20 隔柱 + M5×30；第一层散热盒建议 10 mm M3 铝方块免胶组装。',
        'materials': [
            {
                'name': '欧标 2020 主框架',
                'spec': 'TXCJ-H6-2020 · 13 根 / 3.690 m · 仅 4 处立柱底端 M6 攻牙',
                'tone': 'aluminum',
            },
            {
                'name': '前部 Ø8 光轴与 SK8 开槽支座',
                'spec': 'SFJ8-L250 ×3 + 6 枚 SK8 立式开槽铝合金支座 + 12 块银色 L&T 连接板',
                'tone': 'chrome',
            },
            {
                'name': '5 mm 磨砂亚克力三套件',
                'spec': '250×350 悬空顶板 + 230×155 宜家孔洞洞板 + 第一层 65 mm 高前后 0 门槛镂空盒',
                'tone': 'acrylic',
            },
            {
                'name': '下两层矮款无把手周转箱',
                'spec': '外 300×200×65 / 内 258×160×60 ×2（无抠手孔）+ 6 根 20×20×2 铝角条与铁氟龙带',
                'tone': 'crate',
            },
            {
                'name': '夏季散热与理线设计',
                'spec': '底部 45 mm 进风腔 + 底板 45 槽孔 + 顶板 34.5 mm 360° 排风缝 + 背面 120 mm 无梁直出',
                'tone': 'felt',
            },
        ],
        'renders': [
            {
                'title': '整机装配总览（侧板+加高顶板合体）',
                'tag': '整机总览',
                'caption': '主体 250×382.8×400 mm（含右侧洞洞板 275 mm），前部配 6 枚标准 SK8 立式开槽光轴支座与 65 mm 矮款无把手周转箱。',
                'src': 'furniture/mac-mini-rack/output/step/整机装配总览.png',
            },
            {
                'title': '三层抽屉与散热盒全拉出',
                'tag': '三层抽拉',
                'caption': '三层箱盒均越过前部 Ø8 实心光轴与 SK8 支座顺滑抽出，通过 60 / 140 / 220 mm 行程 0 碰撞实核。',
                'src': 'furniture/mac-mini-rack/output/step/三层抽屉全拉出预览.png',
            },
            {
                'title': '第一层前后留空镂空散热盒与主机',
                'tag': '主机散热仓',
                'caption': '65 mm 高 5 mm 磨砂亚克力免胶机械盒，前 150 / 后 160 mm 全高 0 mm 门槛留空，海备思 MC60 Pro 与 Mac mini M4 零遮挡。',
                'src': 'furniture/mac-mini-rack/output/step/第一层镂空散热盒与主机细节.png',
            },
            {
                'title': '背面 120 mm 全敞口走线与槽内角槽件',
                'tag': '背面走线',
                'caption': '最上层后横梁压在 Z255–275（盒底下方），背面 120 mm 无横梁直出电源/雷电/HDMI 线，6 只 TPDG-206-D5 隐形锁合。',
                'src': 'furniture/mac-mini-rack/output/step/背面无遮挡走线与槽内连接.png',
            },
            {
                'title': '右侧 230×155 宜家孔洞洞板与耳机挂钩',
                'tag': '右侧洞洞板',
                'caption': '4 根 Ø12×20 隔柱直锁中/上侧梁外槽，避开四角 L&T 连接板各留 10 mm，60 mm 耳机挂钩自然垂挂离桌约 50 mm。',
                'src': 'furniture/mac-mini-rack/output/step/右侧洞洞板与耳机挂钩特写.png',
            },
            {
                'title': '前部 SK8 光轴支座与铝角条托轨',
                'tag': '骨架与托轨',
                'caption': '6 枚标准 SK8 开槽支座竖装直锁前立柱槽，配合 6 根 20×20×2 阳极氧化铝角条 + 0.5 mm 铁氟龙顺滑胶带替代 3D 打印滑轨。',
                'src': 'furniture/mac-mini-rack/output/step/前部光轴外骨骼与角条托轨.png',
            },
            {
                'title': '底部 45 mm 进风腔与 45 槽孔镂空底板仰视',
                'tag': '底部风道',
                'caption': '搭配 65 mm 矮箱后底部冷风腔高达 45 mm，冷空气直吹底板 45 个散热槽孔，中心预留 4 孔 8010 静音 USB 风扇升级位。',
                'src': 'furniture/mac-mini-rack/output/step/底部全镂空散热底板仰视.png',
            },
            {
                'title': '5 mm 磨砂亚克力 3 份 1:1 DXF 激光下料总览',
                'tag': '激光下料图',
                'caption': '包含悬空顶板（250×350）、右侧宜家孔洞洞板（230×155）及第一层 65 mm 散热盒 7 件套展开轮廓，全部闭环无误。',
                'src': 'furniture/mac-mini-rack/output/step/亚克力板件1比1激光下料总览.png',
            },
        ],
        'productionFiles': [
            {
                'code': '3D',
                'format': 'HTML',
                'size': f"离线 {fsize('furniture/mac-mini-rack/output/桌面光轴主机架_3D模块化安装教程.html')}",
                'name': '3D 模块化安装教程 & STEP 检查器',
                'desc': '309 个实模零件，9 步入位动画，支持三层独立拉抽、爆炸图、风道剖切与主机显示开关',
                'path': 'furniture/mac-mini-rack/output/桌面光轴主机架_3D模块化安装教程.html',
                'action': 'open',
            },
            {
                'code': 'STEP',
                'format': 'STEP',
                'size': fsize('furniture/mac-mini-rack/output/step/桌面光轴主机架_整机装配.step'),
                'name': '桌面光轴主机架_整机装配.step',
                'desc': '309 个实体全装配体（含标准 SK8 光轴支座与原厂 2020 截面），静态与三层抽拉 0 碰撞',
                'path': 'furniture/mac-mini-rack/output/step/桌面光轴主机架_整机装配.step',
                'action': 'download',
            },
            {
                'code': 'DXF-1',
                'format': 'DXF',
                'size': fsize('furniture/mac-mini-rack/output/dxf/悬空顶板_250x350_5mm.dxf'),
                'name': '悬空顶板_250x350_5mm.dxf',
                'desc': '5 mm 磨砂亚克力加高悬空顶板 1:1 切割图（四角 R10 + 4×Ø5.5 沉孔位）',
                'path': 'furniture/mac-mini-rack/output/dxf/悬空顶板_250x350_5mm.dxf',
                'action': 'download',
            },
            {
                'code': 'DXF-2',
                'format': 'DXF',
                'size': fsize('furniture/mac-mini-rack/output/dxf/右侧洞洞板_230x155_宜家孔_5mm.dxf'),
                'name': '右侧洞洞板_230x155_宜家孔_5mm.dxf',
                'desc': '5 mm 磨砂亚克力右侧宜家 SKÅDIS 洞洞板（23 槽孔 + 4 固定孔，避让四角 L&T 板）',
                'path': 'furniture/mac-mini-rack/output/dxf/右侧洞洞板_230x155_宜家孔_5mm.dxf',
                'action': 'download',
            },
            {
                'code': 'DXF-3',
                'format': 'DXF',
                'size': fsize('furniture/mac-mini-rack/output/dxf/第一层镂空散热盒_5mm亚克力展开件.dxf'),
                'name': '第一层镂空散热盒_5mm亚克力展开件.dxf',
                'desc': '7 件展开套图：45 槽孔底板 + 预留 8010 风扇孔 + 60 mm 通风侧板 + 前后 0 门槛窄耳',
                'path': 'furniture/mac-mini-rack/output/dxf/第一层镂空散热盒_5mm亚克力展开件.dxf',
                'action': 'download',
            },
            {
                'code': 'BOM',
                'format': 'XLSX',
                'size': fsize('furniture/mac-mini-rack/output/fabrication/嘉立创FA_BOM批量导入表.xlsx'),
                'name': '嘉立创FA_BOM批量导入表.xlsx',
                'desc': '16 项嘉立创 FA 2020 连接件、Ø8 光轴、SK8 支座与紧固件一键批量导入表',
                'path': 'furniture/mac-mini-rack/output/fabrication/嘉立创FA_BOM批量导入表.xlsx',
                'action': 'download',
            },
            {
                'code': 'TXT',
                'format': 'TXT',
                'size': fsize('furniture/mac-mini-rack/output/fabrication/嘉立创FA_文本粘贴导入.txt'),
                'name': '嘉立创FA_文本粘贴导入.txt',
                'desc': '可直接粘贴到嘉立创 FA 批量选型框的料号与数量文本',
                'path': 'furniture/mac-mini-rack/output/fabrication/嘉立创FA_文本粘贴导入.txt',
                'action': 'download',
            },
            {
                'code': 'CUT',
                'format': 'CSV',
                'size': fsize('furniture/mac-mini-rack/output/fabrication/型材切料与攻牙.csv'),
                'name': '型材切料与攻牙.csv',
                'desc': '13 根欧标 2020 型材切长、坐标与 4 处底端 M6 攻牙明细（净长 3.69 m）',
                'path': 'furniture/mac-mini-rack/output/fabrication/型材切料与攻牙.csv',
                'action': 'download',
            },
            {
                'code': 'NODE',
                'format': 'CSV',
                'size': fsize('furniture/mac-mini-rack/output/fabrication/节点连接明细.csv'),
                'name': '节点连接明细.csv',
                'desc': '12 块外置 L&T 平板连接件与 6 只背面隐形角槽件 TPDG-206-D5 交点坐标',
                'path': 'furniture/mac-mini-rack/output/fabrication/节点连接明细.csv',
                'action': 'download',
            },
            {
                'code': 'DOC-1',
                'format': 'MD',
                'size': fsize('furniture/mac-mini-rack/采购分单与预算.md'),
                'name': '采购分单与预算.md',
                'desc': '嘉立创 FA、亚克力激光切割与淘宝外购完整分单、避坑提醒与预算汇总',
                'path': 'furniture/mac-mini-rack/采购分单与预算.md',
                'action': 'open',
            },
            {
                'code': 'DOC-2',
                'format': 'MD',
                'size': fsize('furniture/mac-mini-rack/加工与紧固件说明.md'),
                'name': '加工与紧固件说明.md',
                'desc': '三轴坐标系、夏季散热风道实测净空、螺钉长度硬规则与 9 步组装顺序',
                'path': 'furniture/mac-mini-rack/加工与紧固件说明.md',
                'action': 'open',
            },
        ],
        'archivedFiles': [],
        'cutList': cut_rows,
        'bomList': bom_rows,
        'externalBuys': [
            {
                'item': '5 mm 磨砂透明亚克力 3 份 DXF 激光切割（共 9 块）',
                'spec': '悬空顶板 250×350 ×1 · 右侧宜家孔洞洞板 230×155 ×1 · 第一层 65 mm 高镂空散热盒 7 件套',
                'note': '上传 3 份 1:1 DXF 合单切割（约 ¥95–125），顶板 4 孔可请商家顺做 90° M5 沉孔',
            },
            {
                'item': '矮款无把手平口周转箱（下两层抽屉）',
                'spec': '外径 300×200×65 mm / 内径 258×160×60 mm（四面封闭加强筋无把手孔），2 只',
                'note': '下单前核对外宽 ≤ 200 mm、外长 ≤ 300 mm、外高 65–70 mm（底部给主机仓留足 45 mm 进风腔）',
            },
            {
                'item': '20×20×2 mm 阳极氧化铝角条托轨 + 背胶铁氟龙顺滑胶带',
                'spec': '铝角条切长 306 mm × 6 根（单面 3×Ø4.5 孔）+ 15 mm 宽 × 0.5 mm 厚铁氟龙带 1 卷',
                'note': '替代原型 3D 打印滑轨，倒 L 安装托面齐平侧梁顶，配 EDDM-M4-L6 静音顺滑抽拉',
            },
            {
                'item': '铝合金顶板支柱 + 右侧洞洞板空心隔柱',
                'spec': 'Ø12×120 mm 双端 M5 内牙银色氧化柱 × 4 + Ø12×20 mm 通孔 Ø5.5 空心隔柱 × 4',
                'note': '选本色喷砂氧化银与 2020 型材同色；洞洞板隔柱配 BOM 中 M5×30（切勿买 L35）',
            },
            {
                'item': '10 mm 铝合金 M3 连接方块 + M3×10 螺钉（第一层散热盒免胶组装）',
                'spec': '10×10×10 mm 六面/三面 M3 铝方块 × 10 颗 + M3×10 不锈钢螺钉 30 颗',
                'note': '纯机械锁合第一层亚克力散热盒，耐夏季高热不脱胶、方便整盒拆卸清洗',
            },
            {
                'item': '宜家 SKÅDIS 耳机挂钩（+ 选配 8010 静音 USB 散热风扇）',
                'spec': '适配 5×15 mm 宜家槽孔、外伸 ~60 mm 耳机架；选配 80×80×10 mm 5V USB 风扇',
                'note': '耳机挂于上排中槽离桌约 50 mm；盛夏高负载时风扇可直接拧入底板预留 71.5×71.5 四孔',
            },
        ],
    }

    data['pieces'] = [p for p in data['pieces'] if p['id'] != 'mac-mini-rack']
    data['pieces'].append(p2)
    CAT_PATH.write_text(prefix + json.dumps(data, ensure_ascii=False, indent=2) + ';\n', encoding='utf-8')
    print(f'Synced catalog.js -> Piece 02: {p2["summary"]["oemParts"]} parts, {p2["envelopeMm"]}, {p2["summary"]["jlcfaTotal"]}')


if __name__ == '__main__':
    main()
