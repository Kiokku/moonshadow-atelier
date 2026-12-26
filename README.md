# 月影工坊 · 铝型材家具图录

铝型材模块化家具展示页与图纸归档库，收录每件家具的离线 3D 安装教程、整机 STEP 模型、1:1 DXF 下料图、型材切料攻牙表与嘉立创 FA BOM 清单。

- 在线展示页（GitHub Pages）：<https://kiokku.github.io/moonshadow-atelier/>
- 01 咖啡角置物架 v2.3 整机 STEP（86.2 MB）：见 [GitHub Release `coffee-corner-v2.3`](https://github.com/Kiokku/moonshadow-atelier/releases/tag/coffee-corner-v2.3)

## 本地预览

```bash
python3 -m http.server 8765 --bind 127.0.0.1
```

随后在浏览器打开 `http://127.0.0.1:8765/`，或直接双击打开 `index.html`。

## 仓库目录结构

```text
moonshadow-atelier/
├── index.html                  # 展示页入口
├── styles/main.css             # 页面样式
├── scripts/app.js              # 多作品切换、图集灯箱与检索筛选逻辑
├── data/catalog.js             # 多家具作品清单、切料表与 BOM 数据源
├── assets/                     # 自托管字体与首屏展示图
├── DESIGN.md                   # 视觉与设计系统规范
├── .github/workflows/          # GitHub Pages 自动部署工作流
└── furniture/
    ├── coffee-corner/          # 01 咖啡角置物架 v2.3
    │   ├── cad/                # build123d / ezdxf 参数化建模脚本与 OEM 标准件
    │   └── output/
    │       ├── step/           # 多角度渲染图（大体积整机 STEP 托管于 Release）
    │       ├── dxf/            # 1:1 木板 / 亚克力 CNC 下料图
    │       ├── fabrication/    # 切料攻牙 CSV + 嘉立创 BOM.xlsx
    │       └── *_3D模块化安装教程.html
    ├── mac-mini-rack/          # 02 桌面光轴主机架 v1.1（Mac mini M4 + MC60 Pro 散热定制）
    │   ├── cad/                # build123d / ezdxf / 离线 WebGL2 教程与渲染管线
    │   └── output/
    │       ├── step/           # 20.7 MB 整机 STEP + 8 张多角度渲染与 DXF 下料总览
    │       ├── dxf/            # 悬空顶板 / 右侧宜家孔洞洞板 / 第一层镂空散热盒 3 份 1:1 DXF
    │       ├── fabrication/    # 13 根 2020 切料攻牙 CSV + 16 项嘉立创 BOM.xlsx
    │       └── *_3D模块化安装教程.html
    └── <next-furniture>/       # 后续新增家具独立目录
```

## 新增一件家具的步骤

1. 在 `furniture/` 下新建英文短名文件夹（如 `furniture/standing-desk/`），按同样结构放入 `cad/` 与 `output/`。
2. 产出整机 `.step`、下料 `.dxf`、切料 CSV、嘉立创 BOM、多角度渲染 PNG 以及离线 3D 安装教程 HTML；体积超过 50 MB 的整机 `.step` 建议通过 GitHub Release 托管，并在 `.gitignore` 中忽略本地大文件。
3. 在 `data/catalog.js` 的 `ATELIER_CATALOG.pieces` 数组中追加一条新作品对象（并从 `upcomingSlots` 中移除对应占位项），推送到 `main` 分支后 GitHub Actions 会自动更新线上 GitHub Pages。
