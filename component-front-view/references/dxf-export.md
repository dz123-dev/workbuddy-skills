# CAD（DWG / DXF）输出规范（dxf-export）

**默认交付 `.dwg`（AutoCAD 2013，Header `AC1027`）**：用户 2026-12-19 明确要求「以后都是 DWG 格式发我」。流程：ezdxf 生成 DXF（R2013，ASCII，mm，1:1）→ `scripts/dxf_to_dwg.py` 转 DWG → 回读校验；DXF 只作源文件/备用。交付时 DWG 为主，SVG/HTML 备查。

## 0. DXF → DWG（本机已装 AutoCAD 2016）

- 转换器优先级：`ODAFileConverter.exe`（若装了 ODA）→ `C://Program Files\Autodesk\AutoCAD 2016\accoreconsole.exe`；封装在 `scripts/dxf_to_dwg.py`：
  `python scripts/dxf_to_dwg.py <in.dxf> [--out x.dwg] [--version 2013]`（打印 engine 与 DWG header 校验）。
- accoreconsole 做法：复制 DXF 到临时目录 → 写 SCR（CRLF：`FILEDIA` `0` `_.SAVEAS` `2013` `<正斜杠输出路径>` `_QUIT`）→ `accoreconsole.exe /i in.dxf /s conv.scr /l en-US` → 取 out.dwg。
  - SCR 用 `chr(13)+chr(10)` 拼行、**路径用正斜杠**：Git Bash 的 heredoc/printf 会把回车换行与反斜杠改写，导致命令串行。
  - AutoCAD 2016 最高原生存 2013 格式（AC1027）；2018 及以后仅对应支持 2018 格式的版本。
- 回读校验（必做）：用 accoreconsole 打开成品 DWG，`_.DXFOUT <tmp.dxf> 16 _QUIT` 导出，再用 ezdxf 核对：层数、块、HATCH/INSERT/TEXT/DIMENSION 数量、8 个标注值（100 / 25 / 14.2 / 14.75×3 / 21.25 / 20.3）、文字内容与 width；并用 ezdxf SVG 后端渲染截图对照原图。
- 实测：134 个模型空间实体经 AutoCAD 往返后为 `HATCH 49 · INSERT 4 · LWPOLYLINE 22 · LINE 16 · CIRCLE 6 · TEXT 29 · DIMENSION 8`，38 层全部保留，标题栏文字宽度因子保留（0.81–1.0）。

示例脚本：`references/examples/tl-sg2105p_dxf.py`（TL-SG2105P 全套，可直接改坐标复用）。

## 1. 坐标系

- `doc = ezdxf.new("R2013")`；`doc.units = ezdxf.units.MM`；`doc.header["$INSUNITS"] = 4`、`$MEASUREMENT = 1`。
- 原点 = 图纸左下角，Y 向上。SVG 的 `(x, y_down)` → DXF `(x, SHEET_H - y_down)`。
- 面板局部 `(x 右, y 下)` → DXF `(OX + x, PY0 - y)`；`PY0 = SHEET_H - OY_DOWN`（150×86 图纸上为 69）。面板占 x 24..124、y 44..69。

## 2. 分层（颜色用真彩色 + ACI 兜底，线宽 1/100 mm）

| 组 | 层名示例 | 说明 |
|---|---|---|
| 轮廓/细节 | `OUTLINE` `DETAIL` | 机身、屏蔽框圆角矩形；倒角高光线（LWPOLYLINE bulge 画圆角：90° 角 bulge=tan22.5°≈0.4142） |
| 端口 | `RJ45_OUTLINE` `RJ45_DETAIL` `RJ45_MARK` | 阶梯开口、卡扣腔、主腔、导向筋、pin bed、lip、白色卡扣标记 |
| 触点/LED | `PINS` `PINS_HL` `LED_RIM` `LED` `LED_CORE` | 金手指线宽 0.50，高光线 0.13 |
| SFP | `SFP_OUTLINE` `SFP_DETAIL` `SFP_HL` | 凹槽、防尘盖、EMI 锯齿 |
| 丝印 | `SILK` `SILK_EMBOSS` | 文字与 PoE 括号线（LWPOLYLINE 开口） |
| 标注 | `DIM` | 真实 DIMENSION 实体，蓝 (31,95,176) |
| 图纸 | `TITLE` `TITLE_TEXT` `TITLE_LABEL` `NOTES` `SHEET_BORDER` | 标题栏、注释、外框 |
| 填充 | `HATCH_PANEL` `HATCH_METAL` `HATCH_PORT` `HATCH_BLACK` `HATCH_CAVITY` `HATCH_DETAIL` `HATCH_PINBED` `HATCH_LIP` `HATCH_WHITE` `HATCH_PUREW` `HATCH_SFP` `HATCH_SFP_COVER` `HATCH_SFP_INNER` `HATCH_SFP_FACET` `HATCH_DARKFILL` | 全部独立成层：冻结 `HATCH_*` 即得纯线框，适合叠加布局 |

- 层建法：`lay = doc.layers.add(name, color=aci); lay.rgb = (r,g,b); lay.dxf.lineweight = lw`。
- Hatch：`h = msp.add_hatch(color=256, dxfattribs={"layer": layer}); h.rgb = RGB[layer]; h.paths.add_polyline_path(pts, is_closed=True)`；**先加全部 hatch，再加线稿/块/文字**，保证矢量渲染次序正确。

## 3. 块

- RJ45 端口做成块：`blk = doc.blocks.new("RJ45_PORT", base_point=(0, 0))`，块内坐标 `(dx, -y_down)`，插入点 = 面板顶边线上端口中心 `(PX0+cx, PY0)`；`msp.add_blockref("RJ45_PORT", (PX0+cx, PY0), dxfattribs={"layer": "0"})`。
- 块内可放多图层图元（轮廓、引脚、LED 圆），插入后按名管理。

## 4. 真实标注（DIMENSION）

- 新建样式：`doc.dimstyles.new("E-STD", dxfattribs={"dimtxt":2.2,"dimasz":1.4,"dimexo":1.0,"dimexe":1.2,"dimgap":0.6,"dimtad":1,"dimdec":2,"dimtxsty":"LATIN","dimlfac":1.0,"dimscale":1.0,"dimclrd":256,"dimclre":256,"dimclrt":256,"dimtih":0,"dimtoh":0})`（256 = BYLAYER，跟随 DIM 层蓝色）。
- 用法：`d = msp.add_linear_dim(base=(mid_x, dimline_y), p1=(x1, y_edge), p2=(x2, y_edge), angle=0, text="14.75", dimstyle="E-STD", dxfattribs={"layer":"DIM"})`；全宽 `text="100"`、总高 `angle=90` + `text="25"`；链式每段一个，`p1/p2` 落在面板底边，`base` 在尺寸线上；最后对全部 `d.render()`。
- 文字覆盖用 `text="14.2"`（不要留 `<>` 以免出现 14.20 与 14.2 不一致）。

## 5. 文字（TEXT）与字体

- 样式（TrueType）：`LATIN=arial.ttf`、`LATIN_B=arialbd.ttf`、`LATIN_BLK=ariblk.ttf`、`CJK=simhei.ttf`；`doc.styles.new(name, dxfattribs={"font": font})`。
- DXF 的 `height` 是字高（约大写高）：`h = svg_font_size × 0.72`；中文按同样规则取值（不同渲染器按 em=height/0.72 解释，统一用 0.72 估算最稳）。
- 宽度锁定：`TEXT.dxf.width`（宽度因子）。用 PIL `ImageFont.truetype(..., 200).getlength(s)/200` 估自然宽（em = h/0.72），`wf = target / natural`。
  - 设备丝印（Logo、型号等）允许拉伸到实测宽（`wf` 夹在 0.55–1.6）。
  - 标题栏/注释用 **fit-only + 10% 安全裕量**：`wf = min(1.0, 0.90 × 可用宽 / 自然宽)`；可用宽 = 单元格宽 − 2.4 mm（左右内边距），注释取 120 mm。经验：ezdxf 的 SVG 渲染器与 AutoCAD 对中文/混排字宽有 5% 左右差异，乘 0.90 后两边都不溢出。
- 对齐：`t.set_placement(p, align=TextEntityAlignment.LEFT / CENTER / RIGHT)`（`p` 为基线点；CENTER 为基线水平居中）。`\n` 不自动换行——多行拆成多条 TEXT。
- 中文在 R2013 DXF 中为 UTF-8，ezdxf 自动处理；避免用 R12（不支持 UTF-8）。

## 6. 校验（必做）

```python
auditor = doc.audit(); print(len(auditor.errors))
doc.set_modelspace_vport(height=98, center=(75, 43))
doc.header["$EXTMIN"] = (0, 0, 0); doc.header["$EXTMAX"] = (150, 86, 0)
doc.saveas(OUT)
```

- 再用 ezdxf 自带 SVG 后端渲染核对（无需 matplotlib）：
  `from ezdxf.addons.drawing import RenderContext, Frontend, layout; from ezdxf.addons.drawing import svg as svg_be; from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy`
  → `SVGBackend()` → `Frontend(ctx, backend, config=Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.COLOR)).draw_layout(msp, finalize=True)` → `backend.get_string(layout.Page(150, 86, layout.Units.mm, margins=layout.Margins.all(0)))`，存 SVG 后用无头 Chrome 截图检查：标题栏文字不越格、注释不出外框、尺寸/端口位置正确。
- 记录：audit 0 错误；链式尺寸闭合；实体数/layer 数。

## 7. 交付话术

- 主交 DXF；说明「R2013、单位 mm、1:1、模型空间、原点=图纸左下角、面板在 (24,44)–(124,69)」；列出关键层名与「冻结 HATCH_* 得纯线框」；如需 DWG 给转换路径；提醒测算尺寸以实物复核。
