// 作品清单、切料攻牙与嘉立创 BOM 数据
window.ATELIER_CATALOG = {
  "studio": {
    "name": "月影工坊",
    "subtitle": "铝型材家具图录",
    "tagline": "自制铝型材家具图纸、切料表与采购清单",
    "totalPlannedSlots": 6
  },
  "pieces": [
    {
      "id": "coffee-corner",
      "number": "01",
      "status": "production",
      "version": "v2.3",
      "badge": "已完工 · v2.3",
      "title": "咖啡角置物架",
      "subtitle": "3030/2020 欧标型材、18 mm 海洋板台面、双层长虹亚克力抽屉、顶灯洞洞板",
      "basePath": "furniture/coffee-corner",
      "heroPlate": "assets/plates/hero-coffee-rack.png",
      "heroPlateWebp": "assets/plates/hero-coffee-rack.webp",
      "heroPlateSize": [719, 1065],
      "dimAnchors": {
        "fl": [0.04, 0.9192],
        "fr": [0.7609, 0.9915],
        "rr": [0.958, 0.9493],
        "topY": 0.038,
        "topX": 0.985,
        "rightX": 0.986
      },
      "tutorialUrl": "furniture/coffee-corner/output/咖啡角置物架_3D模块化安装教程.html",
      "envelopeMm": {
        "w": 981.9,
        "d": 460.0,
        "h": 1465.0,
        "tabletopZ": 850
      },
      "summary": {
        "profileSystem": "3030 / 2020 欧标",
        "profileBars": 57,
        "profileMeters": "16.558 m (3030) + 6.630 m (2020)",
        "machiningOps": 44,
        "oemParts": 751,
        "oemFamilies": 22,
        "clashes": 0,
        "jlcfaTotal": "¥1,015.27",
        "jlcfaTotalAlt": "¥976.83（若杯篮自带滑轨）",
        "jlcfaDate": "2026-12-17 含税",
        "extrusionCost": "¥603.38",
        "hardwareCost": "¥383.61",
        "acrylicCost": "¥28.28（粗纹长虹）",
        "stepShort": "86MB",
        "dxfMeta": "960×450 台面 · 510×274×2",
        "acrylicLabel": "粗纹长虹亚克力 ×2"
      },
      "materials": [
        {
          "name": "欧标 3030 主框架",
          "spec": "TXCK-H6-3030 · 33 根 / 16.558 m · 16 端 M8 攻牙",
          "tone": "aluminum"
        },
        {
          "name": "欧标 2020 抽屉框",
          "spec": "TXCJ-H6-2020 · 24 根 / 6.630 m · 24 端 M6 + 4 处 Z6 沉孔",
          "tone": "aluminum"
        },
        {
          "name": "海洋板台面与 E0 层板",
          "spec": "18 mm 异形台面 (960×450) + 12 mm 普通多层板 ×4 同店合单",
          "tone": "birch"
        },
        {
          "name": "亚克力洞洞板与长虹前板",
          "spec": "4 mm 透明洞洞板 (510×274 ×2) + 5 mm 矩形长虹亚克力 TPNT-T ×2",
          "tone": "acrylic"
        },
        {
          "name": "3000K 暖白灯框与毛毡侧板",
          "spec": "3030 三通/两通悬臂灯框 + 9 mm 深灰 PET 毛毡 + SUS304 J 形挂钩 ×3",
          "tone": "felt"
        }
      ],
      "renders": [
        {
          "title": "整机装配总览",
          "tag": "整机总览",
          "caption": "外廓 981.9 × 460.0 × 1465.0 mm，台面高 Z850，左双层木板仓 + 右杯篮与双长虹亚克力抽屉。",
          "src": "furniture/coffee-corner/output/step/整机装配预览.png"
        },
        {
          "title": "洞洞板与顶灯亮灯效果",
          "tag": "顶灯效果",
          "caption": "3030 端面三通/两通悬臂灯框（Z1435–1465），内嵌 3000K 暖白铝槽灯带与 3 mm 漫射盖板。",
          "src": "furniture/coffee-corner/output/step/洞洞板灯框亮灯预览.png"
        },
        {
          "title": "三层滑轨抽屉全拉出",
          "tag": "抽屉全拉",
          "caption": "三层统一嘉立创 DHJY-D-L350 阻尼钢珠滑轨（0–350 mm 全拉行程零碰撞），下抽距底梁净空 15.0 mm。",
          "src": "furniture/coffee-corner/output/step/抽屉拉开预览.png"
        },
        {
          "title": "抽屉连接与滑轨细节",
          "tag": "滑轨细节",
          "caption": "2020 通长 330 mm 侧梁使 350 mm 内轨三孔 100% 落槽，M4×6 超薄头螺钉防顶槽底。",
          "src": "furniture/coffee-corner/output/step/抽屉连接细节.png"
        },
        {
          "title": "右侧导轨与 J 形挂钩",
          "tag": "右侧挂钩",
          "caption": "SUS304 薄型 J 钩 LC-HGB91-19-ZP2 ×3 直锁右侧 3030 槽口，挂放抹布与咖啡手冲配件。",
          "src": "furniture/coffee-corner/output/step/右侧导轨挂钩.png"
        },
        {
          "title": "左仓层板与 EVA 缓冲承托",
          "tag": "左仓层板",
          "caption": "取消 14 套重型压铸角码，两块 416×426×12 mm E0 多层板经 1 mm EVA 缓冲条平压立柱限位。",
          "src": "furniture/coffee-corner/output/step/左仓层板与侧梁.png"
        },
        {
          "title": "左侧深灰 PET 毛毡背板",
          "tag": "左侧毛毡",
          "caption": "444 × 781 × 9 mm 深灰 PET 毛毡板，6 处 M5×16 + Ø15 加大垫圈锁入左侧立柱槽。",
          "src": "furniture/coffee-corner/output/step/左侧毛毡板预览.png"
        },
        {
          "title": "2020 高前板低侧框单抽",
          "tag": "单抽结构",
          "caption": "前框 TPDH-206 两通/三通 + Z6 沉孔隐藏锁紧上侧梁，纯矩形长虹亚克力上下入槽免切角。",
          "src": "furniture/coffee-corner/output/step/高前板低侧框_单抽.png"
        },
        {
          "title": "抽屉底框与免打钉托件",
          "tag": "抽屉底框",
          "caption": "后下角 TPDB 角码 + TPDG-206-D5 槽内角槽件锁定三轴，4 只 TPDQ-206-D-20 卡扣托承托 12 mm 木底板。",
          "src": "furniture/coffee-corner/output/step/抽屉底框与四角固定件.png"
        },
        {
          "title": "海洋板台面异形俯视尺寸图",
          "tag": "台面下料图",
          "caption": "960 × 450 × 18 mm 海洋板后沿双缺口避让中后、右后两根通长 3030 立柱。",
          "src": "furniture/coffee-corner/output/step/台面俯视尺寸图.png"
        }
      ],
      "productionFiles": [
        {
          "code": "3D",
          "format": "HTML",
          "size": "离线 3.2 MB",
          "name": "3D 模块化安装教程 & STEP 查看器",
          "desc": "751 个原厂零件实模，15 步组装动画，支持拉抽、剖切与测距",
          "path": "furniture/coffee-corner/output/咖啡角置物架_3D模块化安装教程.html",
          "action": "open"
        },
        {
          "code": "STEP",
          "format": "STEP",
          "size": "86.2 MB · Release",
          "name": "咖啡角置物架_整机装配.step",
          "desc": "全套 22 类嘉立创 FA 原厂 STEP 装配体，已确认无干涉，可直接上传 3D 报价（托管于 GitHub Release）",
          "path": "https://github.com/Kiokku/moonshadow-atelier/releases/download/coffee-corner-v2.3/coffee-corner-v2.3-full-assembly.step",
          "action": "download"
        },
        {
          "code": "DXF-1",
          "format": "DXF",
          "size": "15.8 KB",
          "name": "海洋板台面_异形下料.dxf",
          "desc": "960 × 450 × 18 mm 海洋板台面 1:1 避柱缺口下料图（单位 mm）",
          "path": "furniture/coffee-corner/output/dxf/海洋板台面_异形下料.dxf",
          "action": "download"
        },
        {
          "code": "DXF-2",
          "format": "DXF",
          "size": "33.6 KB",
          "name": "亚克力洞洞板_510x274_两片同图.dxf",
          "desc": "4 mm 透明亚克力洞洞板 ×2（每片 170 孔 Ø6 + 4 孔 Ø5.5 直锁前槽）",
          "path": "furniture/coffee-corner/output/dxf/亚克力洞洞板_510x274_两片同图.dxf",
          "action": "download"
        },
        {
          "code": "BOM",
          "format": "XLSX",
          "size": "9.9 KB",
          "name": "嘉立创FA_BOM批量导入表.xlsx",
          "desc": "26 项标准配件与紧固件一键导入表，已按起订量与倍数核对",
          "path": "furniture/coffee-corner/output/fabrication/嘉立创FA_BOM批量导入表.xlsx",
          "action": "download"
        },
        {
          "code": "TXT",
          "format": "TXT",
          "size": "3.3 KB",
          "name": "嘉立创FA_文本粘贴导入.txt",
          "desc": "可直接复制到嘉立创 FA 批量下单框的料号与数量文本",
          "path": "furniture/coffee-corner/output/fabrication/嘉立创FA_文本粘贴导入.txt",
          "action": "download"
        },
        {
          "code": "CUT",
          "format": "CSV",
          "size": "5.5 KB",
          "name": "型材切料与攻牙.csv",
          "desc": "57 根型材切长、坐标与 44 处端面攻丝、Z6 沉孔明细",
          "path": "furniture/coffee-corner/output/fabrication/型材切料与攻牙.csv",
          "action": "download"
        },
        {
          "code": "NODE",
          "format": "CSV",
          "size": "8.4 KB",
          "name": "角码节点.csv",
          "desc": "66 处柜架、抽屉及灯框角码与内置角槽件交点位置",
          "path": "furniture/coffee-corner/output/fabrication/角码节点.csv",
          "action": "download"
        },
        {
          "code": "DOC-1",
          "format": "MD",
          "size": "18.4 KB",
          "name": "置物架采购分单.md",
          "desc": "嘉立创与淘宝分单清单、含税报价与下单顺序",
          "path": "furniture/coffee-corner/置物架采购分单.md",
          "action": "open"
        },
        {
          "code": "DOC-2",
          "format": "MD",
          "size": "10.2 KB",
          "name": "加工与紧固件.md",
          "desc": "整架坐标尺寸、滑轨孔位核对与螺钉长度说明",
          "path": "furniture/coffee-corner/加工与紧固件.md",
          "action": "open"
        },
        {
          "code": "DOC-3",
          "format": "MD",
          "size": "5.1 KB",
          "name": "抽屉单件装配核对.md",
          "desc": "DHJY-D-L350 实装间隙复核与长虹亚克力免切角装槽记录",
          "path": "furniture/coffee-corner/抽屉单件装配核对.md",
          "action": "open"
        },
        {
          "code": "PDF",
          "format": "PDF",
          "size": "155 KB",
          "name": "咖啡架抽屉详图.pdf",
          "desc": "抽屉结构参考详图（下单以 v2.3 采购分单和 2020 抽屉方案为准）",
          "path": "furniture/coffee-corner/output/pdf/咖啡架抽屉详图.pdf",
          "action": "open"
        }
      ],
      "archivedFiles": [
        {
          "name": "设计说明.md（早期 4040 旧稿）",
          "reason": "早期 4040 / 台面高 900 mm 询价历史稿，请勿按此表放料采购",
          "path": "furniture/coffee-corner/设计说明.md"
        },
        {
          "name": "采购BOM.csv / 抽屉采购BOM.csv",
          "reason": "旧 4040 与整盒粘接亚克力 A01–A06 停用方案，切勿与 v2.3 混用",
          "path": "furniture/coffee-corner/采购BOM.csv"
        },
        {
          "name": "亚克力洞洞板_490x274_两片同图.dxf",
          "reason": "旧 490 mm 窄版洞洞板，现行 v2.3 已改为 510 mm 与后柱外缘齐平",
          "path": "furniture/coffee-corner/output/dxf/亚克力洞洞板_490x274_两片同图.dxf"
        },
        {
          "name": "连接板件_P01-P06_按厚度分层.dxf",
          "reason": "非标金属加工板已全部废止，v2.3 已改为全嘉立创原厂标准件",
          "path": "furniture/coffee-corner/output/dxf/连接板件_P01-P06_按厚度分层.dxf"
        }
      ],
      "cutList": [
        {
          "id": "F01",
          "group": "frame",
          "purpose": "3030 主框架立柱",
          "sku": "TXCK-H6-3030",
          "lengthMm": 787,
          "axis": "Z",
          "startOp": "M8x1.25 深20",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F02",
          "group": "frame",
          "purpose": "3030 主框架立柱",
          "sku": "TXCK-H6-3030",
          "lengthMm": 787,
          "axis": "Z",
          "startOp": "M8x1.25 深20",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F03",
          "group": "frame",
          "purpose": "3030 主框架立柱",
          "sku": "TXCK-H6-3030",
          "lengthMm": 787,
          "axis": "Z",
          "startOp": "M8x1.25 深20",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F04",
          "group": "frame",
          "purpose": "3030 主框架立柱",
          "sku": "TXCK-H6-3030",
          "lengthMm": 1390,
          "axis": "Z",
          "startOp": "M8x1.25 深20",
          "endOp": "M8x1.25 深20",
          "sideOp": "无"
        },
        {
          "id": "F05",
          "group": "frame",
          "purpose": "3030 主框架立柱",
          "sku": "TXCK-H6-3030",
          "lengthMm": 787,
          "axis": "Z",
          "startOp": "M8x1.25 深20",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F06",
          "group": "frame",
          "purpose": "3030 主框架立柱",
          "sku": "TXCK-H6-3030",
          "lengthMm": 1390,
          "axis": "Z",
          "startOp": "M8x1.25 深20",
          "endOp": "M8x1.25 深20",
          "sideOp": "无"
        },
        {
          "id": "F07",
          "group": "frame",
          "purpose": "3030 左仓横向梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 420,
          "axis": "X",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F08",
          "group": "frame",
          "purpose": "3030 右仓横向梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 450,
          "axis": "X",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F09",
          "group": "frame",
          "purpose": "3030 左仓横向梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 420,
          "axis": "X",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F10",
          "group": "frame",
          "purpose": "3030 右仓横向梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 450,
          "axis": "X",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F11",
          "group": "frame",
          "purpose": "3030 主框架前后纵梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 390,
          "axis": "Y",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F12",
          "group": "frame",
          "purpose": "3030 主框架前后纵梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 390,
          "axis": "Y",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F13",
          "group": "frame",
          "purpose": "3030 主框架前后纵梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 390,
          "axis": "Y",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F14",
          "group": "frame",
          "purpose": "3030 左仓横向梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 420,
          "axis": "X",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F15",
          "group": "frame",
          "purpose": "3030 右仓横向梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 450,
          "axis": "X",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F16",
          "group": "frame",
          "purpose": "3030 左仓横向梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 420,
          "axis": "X",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F17",
          "group": "frame",
          "purpose": "3030 右仓横向梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 450,
          "axis": "X",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F18",
          "group": "frame",
          "purpose": "3030 主框架前后纵梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 390,
          "axis": "Y",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F19",
          "group": "frame",
          "purpose": "3030 主框架前后纵梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 390,
          "axis": "Y",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F20",
          "group": "frame",
          "purpose": "3030 主框架前后纵梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 390,
          "axis": "Y",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F21",
          "group": "frame",
          "purpose": "3030 左仓层板承托梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 420,
          "axis": "X",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F22",
          "group": "frame",
          "purpose": "3030 左仓层板承托梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 420,
          "axis": "X",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F23",
          "group": "frame",
          "purpose": "3030 左侧加固件",
          "sku": "TXCK-H6-3030",
          "lengthMm": 390,
          "axis": "Y",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F24",
          "group": "frame",
          "purpose": "3030 下抽滑轨支梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 390,
          "axis": "Y",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F25",
          "group": "frame",
          "purpose": "3030 下抽滑轨支梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 390,
          "axis": "Y",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F26",
          "group": "frame",
          "purpose": "3030 中抽滑轨支梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 390,
          "axis": "Y",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F27",
          "group": "frame",
          "purpose": "3030 中抽滑轨支梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 390,
          "axis": "Y",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F28",
          "group": "frame",
          "purpose": "3030 顶层杯篮滑轨支梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 390,
          "axis": "Y",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F29",
          "group": "frame",
          "purpose": "3030 顶层杯篮滑轨支梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 390,
          "axis": "Y",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F30",
          "group": "frame",
          "purpose": "3030 顶部后横梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 450,
          "axis": "X",
          "startOp": "M8x1.25 深20",
          "endOp": "M8x1.25 深20",
          "sideOp": "无"
        },
        {
          "id": "D1-01",
          "group": "lower",
          "purpose": "2020 抽屉前横梁",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 383.8,
          "axis": "X",
          "startOp": "M6x1 深15",
          "endOp": "M6x1 深15",
          "sideOp": "无"
        },
        {
          "id": "D1-02",
          "group": "lower",
          "purpose": "2020 抽屉前横梁",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 383.8,
          "axis": "X",
          "startOp": "M6x1 深15",
          "endOp": "M6x1 深15",
          "sideOp": "无"
        },
        {
          "id": "D1-03",
          "group": "lower",
          "purpose": "2020 抽屉前立柱",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 150,
          "axis": "Z",
          "startOp": "M6x1 深15",
          "endOp": "M6x1 深15",
          "sideOp": "Z=90mm处 JLCFA标准Z6孔: Ø6.5通孔+前侧Ø11沉孔深6.5(锁上侧梁)"
        },
        {
          "id": "D1-04",
          "group": "lower",
          "purpose": "2020 抽屉前立柱",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 150,
          "axis": "Z",
          "startOp": "M6x1 深15",
          "endOp": "M6x1 深15",
          "sideOp": "Z=90mm处 JLCFA标准Z6孔: Ø6.5通孔+前侧Ø11沉孔深6.5(锁上侧梁)"
        },
        {
          "id": "D1-05",
          "group": "lower",
          "purpose": "2020 抽屉后内横梁",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 383.8,
          "axis": "X",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "D1-06",
          "group": "lower",
          "purpose": "2020 抽屉后内横梁",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 383.8,
          "axis": "X",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "D1-07",
          "group": "lower",
          "purpose": "2020 抽屉后立柱",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 80,
          "axis": "Z",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "D1-08",
          "group": "lower",
          "purpose": "2020 抽屉通长下侧梁",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 330,
          "axis": "Y",
          "startOp": "M6x1 深15",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "D1-09",
          "group": "lower",
          "purpose": "2020 抽屉通长上侧梁",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 330,
          "axis": "Y",
          "startOp": "M6x1 深15",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "D1-10",
          "group": "lower",
          "purpose": "2020 抽屉后立柱",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 80,
          "axis": "Z",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "D1-11",
          "group": "lower",
          "purpose": "2020 抽屉通长下侧梁",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 330,
          "axis": "Y",
          "startOp": "M6x1 深15",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "D1-12",
          "group": "lower",
          "purpose": "2020 抽屉通长上侧梁",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 330,
          "axis": "Y",
          "startOp": "M6x1 深15",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "D2-01",
          "group": "middle",
          "purpose": "2020 抽屉前横梁",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 383.8,
          "axis": "X",
          "startOp": "M6x1 深15",
          "endOp": "M6x1 深15",
          "sideOp": "无"
        },
        {
          "id": "D2-02",
          "group": "middle",
          "purpose": "2020 抽屉前横梁",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 383.8,
          "axis": "X",
          "startOp": "M6x1 深15",
          "endOp": "M6x1 深15",
          "sideOp": "无"
        },
        {
          "id": "D2-03",
          "group": "middle",
          "purpose": "2020 抽屉前立柱",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 150,
          "axis": "Z",
          "startOp": "M6x1 深15",
          "endOp": "M6x1 深15",
          "sideOp": "Z=90mm处 JLCFA标准Z6孔: Ø6.5通孔+前侧Ø11沉孔深6.5(锁上侧梁)"
        },
        {
          "id": "D2-04",
          "group": "middle",
          "purpose": "2020 抽屉前立柱",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 150,
          "axis": "Z",
          "startOp": "M6x1 深15",
          "endOp": "M6x1 深15",
          "sideOp": "Z=90mm处 JLCFA标准Z6孔: Ø6.5通孔+前侧Ø11沉孔深6.5(锁上侧梁)"
        },
        {
          "id": "D2-05",
          "group": "middle",
          "purpose": "2020 抽屉后内横梁",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 383.8,
          "axis": "X",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "D2-06",
          "group": "middle",
          "purpose": "2020 抽屉后内横梁",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 383.8,
          "axis": "X",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "D2-07",
          "group": "middle",
          "purpose": "2020 抽屉后立柱",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 80,
          "axis": "Z",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "D2-08",
          "group": "middle",
          "purpose": "2020 抽屉通长下侧梁",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 330,
          "axis": "Y",
          "startOp": "M6x1 深15",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "D2-09",
          "group": "middle",
          "purpose": "2020 抽屉通长上侧梁",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 330,
          "axis": "Y",
          "startOp": "M6x1 深15",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "D2-10",
          "group": "middle",
          "purpose": "2020 抽屉后立柱",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 80,
          "axis": "Z",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "D2-11",
          "group": "middle",
          "purpose": "2020 抽屉通长下侧梁",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 330,
          "axis": "Y",
          "startOp": "M6x1 深15",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "D2-12",
          "group": "middle",
          "purpose": "2020 抽屉通长上侧梁",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 330,
          "axis": "Y",
          "startOp": "M6x1 深15",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "F31",
          "group": "frame",
          "purpose": "3030 顶灯悬臂侧梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 170,
          "axis": "Y",
          "startOp": "M8x1.25 深20",
          "endOp": "M8x1.25 深20",
          "sideOp": "无"
        },
        {
          "id": "F32",
          "group": "frame",
          "purpose": "3030 顶灯悬臂侧梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 170,
          "axis": "Y",
          "startOp": "M8x1.25 深20",
          "endOp": "M8x1.25 深20",
          "sideOp": "无"
        },
        {
          "id": "F33",
          "group": "frame",
          "purpose": "3030 顶灯前横梁",
          "sku": "TXCK-H6-3030",
          "lengthMm": 450,
          "axis": "X",
          "startOp": "M8x1.25 深20",
          "endOp": "M8x1.25 深20",
          "sideOp": "无"
        }
      ],
      "bomList": [
        {
          "index": 1,
          "code": "A01",
          "sku": "TPEA-308-3030-ZP",
          "name": "欧标3030压铸角码套装(含M6×12+垫片+TPAH-N-8-M6) [主柜架40套]",
          "qty": 40,
          "category": "铝型材配件",
          "unitPrice": 2.51,
          "subtotal": 100.4,
          "leadTime": "1 工作日"
        },
        {
          "index": 2,
          "code": "A02",
          "sku": "TPEM-308-M6",
          "name": "欧标3030免打孔L型内置角槽连接件(31×25含2-M6顶丝) [F08/F12/F13]",
          "qty": 6,
          "category": "铝型材配件",
          "unitPrice": 1.63,
          "subtotal": 9.78,
          "leadTime": "现货"
        },
        {
          "index": 3,
          "code": "A03",
          "sku": "TPER-308-T-ZP",
          "name": "欧标3030三维端面三通连接件套装(含M8×20沉头钉+盖帽) [灯框后两角]",
          "qty": 2,
          "category": "铝型材配件",
          "unitPrice": 7.48,
          "subtotal": 14.96,
          "leadTime": "1 工作日"
        },
        {
          "index": 4,
          "code": "A04",
          "sku": "TPER-308-B-ZP",
          "name": "欧标3030二维端面两通连接件套装(含M8×20沉头钉+盖帽) [灯框前两角]",
          "qty": 2,
          "category": "铝型材配件",
          "unitPrice": 6.73,
          "subtotal": 13.46,
          "leadTime": "1 工作日"
        },
        {
          "index": 5,
          "code": "A05",
          "sku": "DABU-D40-M8-L30",
          "name": "橡胶底可调蹄脚(Ø40 M8×30 自带M8锁紧螺母) [6根立柱底端]",
          "qty": 6,
          "category": "铝型材配件",
          "unitPrice": 3.68,
          "subtotal": 22.08,
          "leadTime": "现货"
        },
        {
          "index": 6,
          "code": "A06",
          "sku": "TPEZ-308-G",
          "name": "欧标3030间隔固定块 [顶部灯框漫射亚克力托块]",
          "qty": 4,
          "category": "铝型材配件",
          "unitPrice": 0.4545,
          "subtotal": 1.82,
          "leadTime": "现货（起订 4）"
        },
        {
          "index": 7,
          "code": "A07",
          "sku": "LC-HGB91-19-ZP2",
          "name": "SUS304薄型J形挂钩(宽19 ZP2自带欧标3030螺丝螺母) [右侧3只]",
          "qty": 3,
          "category": "铝型材配件",
          "unitPrice": 5.61,
          "subtotal": 16.83,
          "leadTime": "1 工作日"
        },
        {
          "index": 8,
          "code": "B01",
          "sku": "TPDB-206-2020-ZP",
          "name": "欧标2020压铸角码套装(自带M5×10+垫片+TPAA-N-6-M5) [两抽共12套,已去后下角冗余]",
          "qty": 12,
          "category": "铝型材配件",
          "unitPrice": 1.6,
          "subtotal": 19.2,
          "leadTime": "1 工作日"
        },
        {
          "index": 9,
          "code": "B02",
          "sku": "TPDG-206-D5",
          "name": "欧标2020免打孔L型内置角槽连接件(25×25含2-M5顶丝) [两抽后下角]",
          "qty": 4,
          "category": "铝型材配件",
          "unitPrice": 0.6045,
          "subtotal": 2.42,
          "leadTime": "现货"
        },
        {
          "index": 10,
          "code": "B03",
          "sku": "TPDH-206-T-ZP",
          "name": "欧标2020三维端面三通连接件套装(含M6×12沉头钉+盖帽) [两抽前下角]",
          "qty": 4,
          "category": "铝型材配件",
          "unitPrice": 5.93,
          "subtotal": 23.72,
          "leadTime": "1 工作日"
        },
        {
          "index": 11,
          "code": "B04",
          "sku": "TPDH-206-B-ZP",
          "name": "欧标2020二维端面两通连接件套装(含M6×12沉头钉+盖帽) [两抽前上角]",
          "qty": 4,
          "category": "铝型材配件",
          "unitPrice": 4.73,
          "subtotal": 18.92,
          "leadTime": "现货 / 1 工作日"
        },
        {
          "index": 12,
          "code": "B05",
          "sku": "TPDQ-206-D-20",
          "name": "欧标2020卡扣式层板托(免打钉) [两抽12mm多层板底板承托]",
          "qty": 8,
          "category": "铝型材配件",
          "unitPrice": 0.6461,
          "subtotal": 5.17,
          "leadTime": "现货"
        },
        {
          "index": 13,
          "code": "C01",
          "sku": "DHJY-D-L350",
          "name": "350mm三节阻尼钢珠滑轨(镀锌蓝白 1副=2根 厚12.7±0.4mm) [若成品杯篮自带轨可改为2副]",
          "qty": 3,
          "category": "直线导轨/滑轨",
          "unitPrice": 22.46,
          "subtotal": 67.38,
          "leadTime": "现货（杯篮带轨可减 1 副）"
        },
        {
          "index": 14,
          "code": "C02",
          "sku": "TPAJ-N-8-M4",
          "name": "欧标3030槽8后装弹珠螺母 M4 [三层外轨需18个,购20留备件]",
          "qty": 20,
          "category": "铝型材配件",
          "unitPrice": 0.4186,
          "subtotal": 8.37,
          "leadTime": "现货"
        },
        {
          "index": 15,
          "code": "C03",
          "sku": "TPAB-N-6-M4",
          "name": "欧标2020槽6后装弹珠螺母 M4 [两抽内轨需12个,购14留备件]",
          "qty": 14,
          "category": "铝型材配件",
          "unitPrice": 0.2981,
          "subtotal": 4.17,
          "leadTime": "现货"
        },
        {
          "index": 16,
          "code": "C04",
          "sku": "EDDM-M4-L8",
          "name": "超薄头内六角机螺钉 M4×8 [三层外轨锁3030弹珠螺母,需18]",
          "qty": 20,
          "category": "紧固件",
          "unitPrice": 0.355,
          "subtotal": 7.1,
          "leadTime": "现货"
        },
        {
          "index": 17,
          "code": "C05",
          "sku": "EDDM-M4-L6",
          "name": "超薄头内六角机螺钉 M4×6 [两抽内轨锁2020弹珠螺母,需12,按10倍数起拍20]",
          "qty": 20,
          "category": "紧固件",
          "unitPrice": 0.355,
          "subtotal": 7.1,
          "leadTime": "10 倍数起拍 · 约 7 工作日"
        },
        {
          "index": 18,
          "code": "D01",
          "sku": "TPAH-N-8-M5",
          "name": "欧标3030槽8 T型螺母 M5 [洞洞板8+毛毡板6+台面薄L片6=20个,购24留备件]",
          "qty": 24,
          "category": "铝型材配件",
          "unitPrice": 0.0912,
          "subtotal": 2.19,
          "leadTime": "现货"
        },
        {
          "index": 19,
          "code": "D02",
          "sku": "EDLA-S1-M6-L25",
          "name": "304不锈钢圆柱头内六角螺钉 M6×25 [两抽前立柱Z6沉孔锁上侧梁,需4]",
          "qty": 20,
          "category": "紧固件",
          "unitPrice": 0.2505,
          "subtotal": 5.01,
          "leadTime": "现货"
        },
        {
          "index": 20,
          "code": "D03",
          "sku": "EDLG-S1-M5-L30",
          "name": "304不锈钢平圆头内六角螺钉 M5×30 [4mm洞洞板经20mm隔柱直锁前槽,需8]",
          "qty": 20,
          "category": "紧固件",
          "unitPrice": 0.2179,
          "subtotal": 4.36,
          "leadTime": "现货"
        },
        {
          "index": 21,
          "code": "D04",
          "sku": "EDLG-S1-M5-L16",
          "name": "304不锈钢平圆头内六角螺钉 M5×16 [左侧9mm毛毡板固定,需6]",
          "qty": 50,
          "category": "紧固件",
          "unitPrice": 0.1326,
          "subtotal": 6.63,
          "leadTime": "现货（起订 50）"
        },
        {
          "index": 22,
          "code": "D05",
          "sku": "EPDA-S1W-K-5",
          "name": "304不锈钢加大平垫圈 M5(外径15mm) [毛毡板6+洞洞板8共用]",
          "qty": 100,
          "category": "紧固件",
          "unitPrice": 0.0489,
          "subtotal": 4.89,
          "leadTime": "现货（起订 100）"
        },
        {
          "index": 23,
          "code": "D06",
          "sku": "EDLG-S1-M4-L12",
          "name": "304不锈钢平圆头内六角螺钉 M4×12 [成品杯篮锁内轨用,起订100,若自带轨可删]",
          "qty": 100,
          "category": "紧固件",
          "unitPrice": 0.0701,
          "subtotal": 7.01,
          "leadTime": "现货（起订 100 · 带轨可删）"
        },
        {
          "index": 24,
          "code": "D07",
          "sku": "EPDA-S1W-B-4",
          "name": "304不锈钢平垫圈 M4(外径9mm) [成品杯篮锁内轨用,若自带轨可删]",
          "qty": 200,
          "category": "紧固件",
          "unitPrice": 0.0141,
          "subtotal": 2.83,
          "leadTime": "现货（起订 200 · 带轨可删）"
        },
        {
          "index": 25,
          "code": "D08",
          "sku": "EMLC-S1-N-M4",
          "name": "304不锈钢尼龙防松螺母 M4 [成品杯篮锁内轨用,若自带轨可删]",
          "qty": 100,
          "category": "紧固件",
          "unitPrice": 0.0614,
          "subtotal": 6.14,
          "leadTime": "现货（起订 100 · 带轨可删）"
        },
        {
          "index": 26,
          "code": "D09",
          "sku": "ELLE-S1W-ST4.8-L13",
          "name": "304不锈钢沉头自攻木螺钉 ST4.8×13 [6片台面薄L片锁18mm海洋板底]",
          "qty": 20,
          "category": "紧固件",
          "unitPrice": 0.0835,
          "subtotal": 1.67,
          "leadTime": "现货（起订 20）"
        }
      ],
      "externalBuys": [
        {
          "item": "304 镂空侧装拉篮（优选带下方独立接水盘）",
          "spec": "适配 450 mm 柜体，内轨净距 423.8 mm、深 350 mm",
          "note": "若成品自带 350 mm 滑轨，嘉立创 BOM 可减 1 副滑轨及 M4 三件套再省 ¥38.44"
        },
        {
          "item": "12 mm 普通 E0 多层实木板（4 块同厚合单）",
          "spec": "左仓 416×426×12 ×2 + 抽屉底 382.8×309×12 ×2",
          "note": "抽屉底板建议组框复测后下料"
        },
        {
          "item": "深灰 PET 毛毡板",
          "spec": "444 × 781 × 9 mm，6×Ø5.5 安装孔",
          "note": "配 BOM 中 EPDA-S1W-K-5 与 EDLG-S1-M5-L16 固定"
        },
        {
          "item": "3000K / 24V 暖白 LED 灯带与带罩铝槽",
          "spec": "前后 374 mm ×2、左右 140 mm ×2 + 446×166×3 漫射盖板",
          "note": "内移避开 TPEZ-308-G 固定块 ≥3 mm"
        },
        {
          "item": "Ø12×20 铝合金空心圆隔柱（8 根）",
          "spec": "通孔 Ø5.5，用于 4 mm 洞洞板直锁立柱前槽",
          "note": "务必配 M5×30 螺钉，切勿用 L35 以免顶死槽底"
        },
        {
          "item": "薄不锈钢 L 片（6 片）+ EVA 缓冲条",
          "spec": "20×20×2 mm 无凸台 L 片（配 M5×8/10）+ 4 条 412×16×1 mm 背胶 EVA",
          "note": "替代 14 套重型角码固定台面与左仓隔板"
        }
      ],
      "cautionHtml": "附件里保留的 4 份早期 <strong>4040 / P01–P06</strong> 旧稿与现行 <strong>v2.3（3030/2020）</strong> 不通用，不要混进嘉立创订单；洞洞板隔柱请配 <strong>M5×30</strong> 螺钉，不要买 L35。",
      "externalAlertHtml": "4 mm 洞洞板经 20 mm 隔柱直锁立柱前槽，请用 <strong>M5×30</strong>（不要买 L35，会顶到底）；台面 6 片薄不锈钢 L 片锁 3030 顶槽，只用 <strong>M5×8 / M5×10</strong>（不要用 L16）。"
    },
    {
      "id": "mac-mini-rack",
      "number": "02",
      "status": "production",
      "version": "v1.1",
      "badge": "已完工 · v1.1",
      "title": "桌面光轴主机架",
      "subtitle": "2020 欧标型材、前部 Ø8 实心镀铬光轴配 SK8 立式开槽支座、第一层 Mac mini M4 + MC60 Pro 全镂空前后留空散热仓、右侧宜家孔洞洞板与加高悬空顶板",
      "basePath": "furniture/mac-mini-rack",
      "heroPlate": "assets/plates/hero-mac-mini-rack.png",
      "heroPlateWebp": "assets/plates/hero-mac-mini-rack.webp",
      "heroPlateSize": [726, 858],
      "dimAnchors": {
        "fl": [0.1125, 0.8741],
        "fr": [0.5145, 0.993],
        "rr": [0.9283, 0.7774],
        "topY": 0.036,
        "topX": 0.983,
        "rightX": 0.99
      },
      "tutorialUrl": "furniture/mac-mini-rack/output/桌面光轴主机架_3D模块化安装教程.html",
      "envelopeMm": {
        "w": 250,
        "d": 382.8,
        "h": 400
      },
      "summary": {
        "profileSystem": "2020 欧标 + Ø8 光轴",
        "profileBars": 13,
        "profileMeters": "3.690 m (2020) + 0.750 m (Ø8 光轴)",
        "machiningOps": 4,
        "oemParts": 309,
        "oemFamilies": 16,
        "clashes": 0,
        "jlcfaTotal": "¥215.60",
        "jlcfaTotalAlt": "含 5mm 亚克力与双箱全套预估 ¥375–420",
        "jlcfaDate": "2026-12-26 参考",
        "extrusionCost": "¥61.95",
        "hardwareCost": "¥153.65",
        "acrylicLabel": "5mm 磨砂亚克力 3 份 DXF（外发）",
        "acrylicCost": "约 ¥95–125",
        "stepShort": "22MB",
        "dxfMeta": "顶板 250×350 · 洞洞板 · 镂空盒"
      },
      "cautionHtml": "前部光轴采用 <strong>SK8 标准立式开槽支座</strong>（孔距 32 mm 竖锁前立柱槽，每枚 2×M5×10）；右侧 5 mm 磨砂洞洞板配 <strong>M5×30</strong>（勿买 L35）；三层铝角条托轨配 <strong>EDDM-M4-L6</strong> 超薄头螺钉。",
      "externalAlertHtml": "下两层选用<strong>外高 65 mm 无把手矮款平口周转箱</strong>（内 258×160×60），使第一层底部形成高达 45 mm 的冷风进风腔；右侧洞洞板配 Ø12×20 隔柱 + M5×30；第一层散热盒建议 10 mm M3 铝方块免胶组装。",
      "materials": [
        {
          "name": "欧标 2020 主框架",
          "spec": "TXCJ-H6-2020 · 13 根 / 3.690 m · 仅 4 处立柱底端 M6 攻牙",
          "tone": "aluminum"
        },
        {
          "name": "前部 Ø8 光轴与 SK8 开槽支座",
          "spec": "SFJ8-L250 ×3 + 6 枚 SK8 立式开槽铝合金支座 + 12 块银色 L&T 连接板",
          "tone": "chrome"
        },
        {
          "name": "5 mm 磨砂亚克力三套件",
          "spec": "250×350 悬空顶板 + 230×155 宜家孔洞洞板 + 第一层 65 mm 高前后 0 门槛镂空盒",
          "tone": "acrylic"
        },
        {
          "name": "下两层矮款无把手周转箱",
          "spec": "外 300×200×65 / 内 258×160×60 ×2（无抠手孔）+ 6 根 20×20×2 铝角条与铁氟龙带",
          "tone": "crate"
        },
        {
          "name": "夏季散热与理线设计",
          "spec": "底部 45 mm 进风腔 + 底板 45 槽孔 + 顶板 34.5 mm 360° 排风缝 + 背面 120 mm 无梁直出",
          "tone": "felt"
        }
      ],
      "renders": [
        {
          "title": "整机装配总览（侧板+加高顶板合体）",
          "tag": "整机总览",
          "caption": "主体 250×382.8×400 mm（含右侧洞洞板 275 mm），前部配 6 枚标准 SK8 立式开槽光轴支座与 65 mm 矮款无把手周转箱。",
          "src": "furniture/mac-mini-rack/output/step/整机装配总览.png"
        },
        {
          "title": "三层抽屉与散热盒全拉出",
          "tag": "三层抽拉",
          "caption": "三层箱盒均越过前部 Ø8 实心光轴与 SK8 支座顺滑抽出，通过 60 / 140 / 220 mm 行程 0 碰撞实核。",
          "src": "furniture/mac-mini-rack/output/step/三层抽屉全拉出预览.png"
        },
        {
          "title": "第一层前后留空镂空散热盒与主机",
          "tag": "主机散热仓",
          "caption": "65 mm 高 5 mm 磨砂亚克力免胶机械盒，前 150 / 后 160 mm 全高 0 mm 门槛留空，海备思 MC60 Pro 与 Mac mini M4 零遮挡。",
          "src": "furniture/mac-mini-rack/output/step/第一层镂空散热盒与主机细节.png"
        },
        {
          "title": "背面 120 mm 全敞口走线与槽内角槽件",
          "tag": "背面走线",
          "caption": "最上层后横梁压在 Z255–275（盒底下方），背面 120 mm 无横梁直出电源/雷电/HDMI 线，6 只 TPDG-206-D5 隐形锁合。",
          "src": "furniture/mac-mini-rack/output/step/背面无遮挡走线与槽内连接.png"
        },
        {
          "title": "右侧 230×155 宜家孔洞洞板与耳机挂钩",
          "tag": "右侧洞洞板",
          "caption": "4 根 Ø12×20 隔柱直锁中/上侧梁外槽，避开四角 L&T 连接板各留 10 mm，60 mm 耳机挂钩自然垂挂离桌约 50 mm。",
          "src": "furniture/mac-mini-rack/output/step/右侧洞洞板与耳机挂钩特写.png"
        },
        {
          "title": "前部 SK8 光轴支座与铝角条托轨",
          "tag": "骨架与托轨",
          "caption": "6 枚标准 SK8 开槽支座竖装直锁前立柱槽，配合 6 根 20×20×2 阳极氧化铝角条 + 0.5 mm 铁氟龙顺滑胶带替代 3D 打印滑轨。",
          "src": "furniture/mac-mini-rack/output/step/前部光轴外骨骼与角条托轨.png"
        },
        {
          "title": "底部 45 mm 进风腔与 45 槽孔镂空底板仰视",
          "tag": "底部风道",
          "caption": "搭配 65 mm 矮箱后底部冷风腔高达 45 mm，冷空气直吹底板 45 个散热槽孔，中心预留 4 孔 8010 静音 USB 风扇升级位。",
          "src": "furniture/mac-mini-rack/output/step/底部全镂空散热底板仰视.png"
        },
        {
          "title": "5 mm 磨砂亚克力 3 份 1:1 DXF 激光下料总览",
          "tag": "激光下料图",
          "caption": "包含悬空顶板（250×350）、右侧宜家孔洞洞板（230×155）及第一层 65 mm 散热盒 7 件套展开轮廓，全部闭环无误。",
          "src": "furniture/mac-mini-rack/output/step/亚克力板件1比1激光下料总览.png"
        }
      ],
      "productionFiles": [
        {
          "code": "3D",
          "format": "HTML",
          "size": "离线 938.2 KB",
          "name": "3D 模块化安装教程 & STEP 检查器",
          "desc": "309 个实模零件，9 步入位动画，支持三层独立拉抽、爆炸图、风道剖切与主机显示开关",
          "path": "furniture/mac-mini-rack/output/桌面光轴主机架_3D模块化安装教程.html",
          "action": "open"
        },
        {
          "code": "STEP",
          "format": "STEP",
          "size": "21.6 MB",
          "name": "桌面光轴主机架_整机装配.step",
          "desc": "309 个实体全装配体（含标准 SK8 光轴支座与原厂 2020 截面），静态与三层抽拉 0 碰撞",
          "path": "furniture/mac-mini-rack/output/step/桌面光轴主机架_整机装配.step",
          "action": "download"
        },
        {
          "code": "DXF-1",
          "format": "DXF",
          "size": "16.9 KB",
          "name": "悬空顶板_250x350_5mm.dxf",
          "desc": "5 mm 磨砂亚克力加高悬空顶板 1:1 切割图（四角 R10 + 4×Ø5.5 沉孔位）",
          "path": "furniture/mac-mini-rack/output/dxf/悬空顶板_250x350_5mm.dxf",
          "action": "download"
        },
        {
          "code": "DXF-2",
          "format": "DXF",
          "size": "32.2 KB",
          "name": "右侧洞洞板_230x155_宜家孔_5mm.dxf",
          "desc": "5 mm 磨砂亚克力右侧宜家 SKÅDIS 洞洞板（23 槽孔 + 4 固定孔，避让四角 L&T 板）",
          "path": "furniture/mac-mini-rack/output/dxf/右侧洞洞板_230x155_宜家孔_5mm.dxf",
          "action": "download"
        },
        {
          "code": "DXF-3",
          "format": "DXF",
          "size": "63.8 KB",
          "name": "第一层镂空散热盒_5mm亚克力展开件.dxf",
          "desc": "7 件展开套图：45 槽孔底板 + 预留 8010 风扇孔 + 60 mm 通风侧板 + 前后 0 门槛窄耳",
          "path": "furniture/mac-mini-rack/output/dxf/第一层镂空散热盒_5mm亚克力展开件.dxf",
          "action": "download"
        },
        {
          "code": "BOM",
          "format": "XLSX",
          "size": "7.1 KB",
          "name": "嘉立创FA_BOM批量导入表.xlsx",
          "desc": "16 项嘉立创 FA 2020 连接件、Ø8 光轴、SK8 支座与紧固件一键批量导入表",
          "path": "furniture/mac-mini-rack/output/fabrication/嘉立创FA_BOM批量导入表.xlsx",
          "action": "download"
        },
        {
          "code": "TXT",
          "format": "TXT",
          "size": "2.0 KB",
          "name": "嘉立创FA_文本粘贴导入.txt",
          "desc": "可直接粘贴到嘉立创 FA 批量选型框的料号与数量文本",
          "path": "furniture/mac-mini-rack/output/fabrication/嘉立创FA_文本粘贴导入.txt",
          "action": "download"
        },
        {
          "code": "CUT",
          "format": "CSV",
          "size": "1.3 KB",
          "name": "型材切料与攻牙.csv",
          "desc": "13 根欧标 2020 型材切长、坐标与 4 处底端 M6 攻牙明细（净长 3.69 m）",
          "path": "furniture/mac-mini-rack/output/fabrication/型材切料与攻牙.csv",
          "action": "download"
        },
        {
          "code": "NODE",
          "format": "CSV",
          "size": "2.5 KB",
          "name": "节点连接明细.csv",
          "desc": "12 块外置 L&T 平板连接件与 6 只背面隐形角槽件 TPDG-206-D5 交点坐标",
          "path": "furniture/mac-mini-rack/output/fabrication/节点连接明细.csv",
          "action": "download"
        },
        {
          "code": "DOC-1",
          "format": "MD",
          "size": "9.5 KB",
          "name": "采购分单与预算.md",
          "desc": "嘉立创 FA、亚克力激光切割与淘宝外购完整分单、避坑提醒与预算汇总",
          "path": "furniture/mac-mini-rack/采购分单与预算.md",
          "action": "open"
        },
        {
          "code": "DOC-2",
          "format": "MD",
          "size": "5.6 KB",
          "name": "加工与紧固件说明.md",
          "desc": "三轴坐标系、夏季散热风道实测净空、螺钉长度硬规则与 9 步组装顺序",
          "path": "furniture/mac-mini-rack/加工与紧固件说明.md",
          "action": "open"
        }
      ],
      "archivedFiles": [],
      "cutList": [
        {
          "id": "P01",
          "group": "frame",
          "purpose": "左前立柱",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 300,
          "axis": "Z",
          "startOp": "M6x1 深15",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "P02",
          "group": "frame",
          "purpose": "左后立柱",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 300,
          "axis": "Z",
          "startOp": "M6x1 深15",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "P03",
          "group": "frame",
          "purpose": "右前立柱",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 300,
          "axis": "Z",
          "startOp": "M6x1 深15",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "P04",
          "group": "frame",
          "purpose": "右后立柱",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 300,
          "axis": "Z",
          "startOp": "M6x1 深15",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "S01",
          "group": "frame",
          "purpose": "左侧第3层承重梁",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 310,
          "axis": "Y",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "S02",
          "group": "frame",
          "purpose": "左侧第2层承重梁",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 310,
          "axis": "Y",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "S03",
          "group": "frame",
          "purpose": "左侧第1层承重梁",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 310,
          "axis": "Y",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "S04",
          "group": "frame",
          "purpose": "右侧第3层承重梁",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 310,
          "axis": "Y",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "S05",
          "group": "frame",
          "purpose": "右侧第2层承重梁",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 310,
          "axis": "Y",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "S06",
          "group": "frame",
          "purpose": "右侧第1层承重梁",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 310,
          "axis": "Y",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "R01",
          "group": "frame",
          "purpose": "背面第3层横梁(盒底下方不挡线)",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 210,
          "axis": "X",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "R02",
          "group": "frame",
          "purpose": "背面第2层横梁(盒底下方不挡线)",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 210,
          "axis": "X",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        },
        {
          "id": "R03",
          "group": "frame",
          "purpose": "背面第1层横梁(盒底下方不挡线)",
          "sku": "TXCJ-H6-2020",
          "lengthMm": 210,
          "axis": "X",
          "startOp": "直切",
          "endOp": "直切",
          "sideOp": "无"
        }
      ],
      "bomList": [
        {
          "index": 1,
          "code": "A01",
          "sku": "TPDD-S2-206-2020L",
          "name": "欧标2020 5孔平板L型连接板 (60×60×4mm) [左右上下四角共8块]",
          "qty": 8,
          "category": "铝型材配件",
          "unitPrice": 3.6,
          "subtotal": 28.8,
          "leadTime": "参考含税 · 复刻原型外露L板"
        },
        {
          "index": 2,
          "code": "A02",
          "sku": "TPDD-S2-206-2020T",
          "name": "欧标2020 5孔平板T型连接板 (60×60×4mm) [左右中层共4块]",
          "qty": 4,
          "category": "铝型材配件",
          "unitPrice": 3.8,
          "subtotal": 15.2,
          "leadTime": "参考含税 · 复刻原型外露T板"
        },
        {
          "index": 3,
          "code": "A03",
          "sku": "TPDG-206-D5",
          "name": "欧标2020免打孔L型内置角槽连接件 (25×25 含2-M5顶丝) [背面3根横梁两端]",
          "qty": 6,
          "category": "铝型材配件",
          "unitPrice": 0.6045,
          "subtotal": 3.63,
          "leadTime": "实核含税 · 现货免打孔零凸出"
        },
        {
          "index": 4,
          "code": "A04",
          "sku": "TPDP-G1-2020",
          "name": "欧标2020塑胶端盖 (浅灰/黑) [4根立柱顶端封口,购6留备件]",
          "qty": 6,
          "category": "铝型材配件",
          "unitPrice": 0.25,
          "subtotal": 1.5,
          "leadTime": "参考含税 · 现货"
        },
        {
          "index": 5,
          "code": "A05",
          "sku": "DABU-D25-M6-L20",
          "name": "橡胶防滑底可调金属杯脚 (Ø24~25 M6×20 带锁紧螺母) [4根立柱底端]",
          "qty": 4,
          "category": "铝型材配件",
          "unitPrice": 3.2,
          "subtotal": 12.8,
          "leadTime": "参考含税 · 现货"
        },
        {
          "index": 6,
          "code": "B01",
          "sku": "SFJ8-L250",
          "name": "镀硬铬实心直线光轴 Ø8×L250mm [前部三层标志性外骨骼横杆]",
          "qty": 3,
          "category": "直线运动零件",
          "unitPrice": 6.8,
          "subtotal": 20.4,
          "leadTime": "参考含税 · 实心镀铬有分量"
        },
        {
          "index": 7,
          "code": "B02",
          "sku": "SK8",
          "name": "标准立式开槽Ø8铝合金光轴支座 SK8 (42×14×32.8 孔距32直锁2020前槽) [前部6处]",
          "qty": 6,
          "category": "直线运动零件",
          "unitPrice": 4.8,
          "subtotal": 28.8,
          "leadTime": "参考含税 · 1:1 复刻原型开槽支座"
        },
        {
          "index": 8,
          "code": "C01",
          "sku": "TPAA-N-6-M5",
          "name": "欧标2020槽6 T型螺母 M5 [L/T板60+SK8双孔12+洞洞板4+顶板柱4=80,拍90]",
          "qty": 90,
          "category": "铝型材配件",
          "unitPrice": 0.09,
          "subtotal": 8.1,
          "leadTime": "参考含税 · 现货"
        },
        {
          "index": 9,
          "code": "C02",
          "sku": "TPAB-N-6-M4",
          "name": "欧标2020槽6后装弹珠螺母 M4 [6根角条托轨需18个,拍20留备件]",
          "qty": 20,
          "category": "铝型材配件",
          "unitPrice": 0.2981,
          "subtotal": 5.96,
          "leadTime": "实核含税 · 现货"
        },
        {
          "index": 10,
          "code": "C03",
          "sku": "EDLG-S1-M5-L8",
          "name": "304不锈钢平圆头内六角螺钉 M5×8 [12块L/T连接板共60颗,还原光头螺丝]",
          "qty": 100,
          "category": "紧固件",
          "unitPrice": 0.085,
          "subtotal": 8.5,
          "leadTime": "参考含税 · 起订100"
        },
        {
          "index": 11,
          "code": "C04",
          "sku": "EDLA-S1-M5-L10",
          "name": "304不锈钢圆柱头内六角螺钉 M5×10 [6枚SK8支座上下耳各1共12颗锁前立柱槽]",
          "qty": 20,
          "category": "紧固件",
          "unitPrice": 0.12,
          "subtotal": 2.4,
          "leadTime": "参考含税 · 起订20"
        },
        {
          "index": 12,
          "code": "C05",
          "sku": "EDDM-M4-L6",
          "name": "超薄头内六角机螺钉 M4×6 [6根20×20×2铝角条托轨锁2020槽,需18拍20]",
          "qty": 20,
          "category": "紧固件",
          "unitPrice": 0.355,
          "subtotal": 7.1,
          "leadTime": "实核含税 · 防顶2020槽底"
        },
        {
          "index": 13,
          "code": "C06",
          "sku": "EDLG-S1-M5-L30",
          "name": "304不锈钢平圆头内六角螺钉 M5×30 [5mm洞洞板+20mm隔柱+垫片=26.2mm,需4拍20]",
          "qty": 20,
          "category": "紧固件",
          "unitPrice": 0.2179,
          "subtotal": 4.36,
          "leadTime": "实核含税 · 切勿用L35防顶槽底"
        },
        {
          "index": 14,
          "code": "C07",
          "sku": "EPDA-S1W-K-5",
          "name": "304不锈钢加大平垫圈 M5 (外径15mm) [右侧亚克力洞洞板4点缓冲防裂]",
          "qty": 20,
          "category": "紧固件",
          "unitPrice": 0.055,
          "subtotal": 1.1,
          "leadTime": "参考含税 · 现货"
        },
        {
          "index": 15,
          "code": "C08",
          "sku": "EDLH-S1-M5-L12",
          "name": "304不锈钢沉头内六角螺钉 M5×12 [5mm悬空顶板锁4根Ø12×120支柱顶]",
          "qty": 20,
          "category": "紧固件",
          "unitPrice": 0.11,
          "subtotal": 2.2,
          "leadTime": "参考含税 · 齐平不刮底"
        },
        {
          "index": 16,
          "code": "C09",
          "sku": "EMSC-S1-M5-L14",
          "name": "304不锈钢无头紧定螺柱 M5×14 [4根顶板支柱底锁上层2020侧梁顶槽]",
          "qty": 20,
          "category": "紧固件",
          "unitPrice": 0.14,
          "subtotal": 2.8,
          "leadTime": "参考含税 · 双头连接柱底与T螺母"
        }
      ],
      "externalBuys": [
        {
          "item": "5 mm 磨砂透明亚克力 3 份 DXF 激光切割（共 9 块）",
          "spec": "悬空顶板 250×350 ×1 · 右侧宜家孔洞洞板 230×155 ×1 · 第一层 65 mm 高镂空散热盒 7 件套",
          "note": "上传 3 份 1:1 DXF 合单切割（约 ¥95–125），顶板 4 孔可请商家顺做 90° M5 沉孔"
        },
        {
          "item": "矮款无把手平口周转箱（下两层抽屉）",
          "spec": "外径 300×200×65 mm / 内径 258×160×60 mm（四面封闭加强筋无把手孔），2 只",
          "note": "下单前核对外宽 ≤ 200 mm、外长 ≤ 300 mm、外高 65–70 mm（底部给主机仓留足 45 mm 进风腔）"
        },
        {
          "item": "20×20×2 mm 阳极氧化铝角条托轨 + 背胶铁氟龙顺滑胶带",
          "spec": "铝角条切长 306 mm × 6 根（单面 3×Ø4.5 孔）+ 15 mm 宽 × 0.5 mm 厚铁氟龙带 1 卷",
          "note": "替代原型 3D 打印滑轨，倒 L 安装托面齐平侧梁顶，配 EDDM-M4-L6 静音顺滑抽拉"
        },
        {
          "item": "铝合金顶板支柱 + 右侧洞洞板空心隔柱",
          "spec": "Ø12×120 mm 双端 M5 内牙银色氧化柱 × 4 + Ø12×20 mm 通孔 Ø5.5 空心隔柱 × 4",
          "note": "选本色喷砂氧化银与 2020 型材同色；洞洞板隔柱配 BOM 中 M5×30（切勿买 L35）"
        },
        {
          "item": "10 mm 铝合金 M3 连接方块 + M3×10 螺钉（第一层散热盒免胶组装）",
          "spec": "10×10×10 mm 六面/三面 M3 铝方块 × 10 颗 + M3×10 不锈钢螺钉 30 颗",
          "note": "纯机械锁合第一层亚克力散热盒，耐夏季高热不脱胶、方便整盒拆卸清洗"
        },
        {
          "item": "宜家 SKÅDIS 耳机挂钩（+ 选配 8010 静音 USB 散热风扇）",
          "spec": "适配 5×15 mm 宜家槽孔、外伸 ~60 mm 耳机架；选配 80×80×10 mm 5V USB 风扇",
          "note": "耳机挂于上排中槽离桌约 50 mm；盛夏高负载时风扇可直接拧入底板预留 71.5×71.5 四孔"
        }
      ]
    }
  ],
  "upcomingSlots": [
    {
      "number": "03",
      "slug": "standing-desk",
      "title": "升降工作桌",
      "profile": "4040 / 3030 欧标",
      "note": "准备做一张带隐藏走线槽和理线篮的桌面框架，承重按双屏加主机留出余量。"
    },
    {
      "number": "04",
      "slug": "media-console",
      "title": "影音电视柜",
      "profile": "3030 / 2020 欧标",
      "note": "低重心矮柜，预留功放与游戏机的散热风道和背面理线空间。"
    },
    {
      "number": "05",
      "slug": "rolling-cart",
      "title": "手冲移动推车",
      "profile": "2020 欧标 + 静音脚轮",
      "note": "窄身三层小推车，放磨豆机、手冲壶和日常工具，方便在桌边移动。"
    },
    {
      "number": "06",
      "slug": "open-bookshelf",
      "title": "通顶开放书架",
      "profile": "3030 欧标",
      "note": "按墙面净高做的模块化开放书架，每层间距可沿型材槽微调。"
    }
  ]
};
