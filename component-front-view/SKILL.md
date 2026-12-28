---
name: component-front-view
description: 电气元器件正视图生成器。用户只发一个元器件型号（如 TL-SG2105P、TL-SF1005D、PLC、断路器、交换机、电源、端子、传感器等），或要求找该型号的外形尺寸 / CAD / 外形图 / 正视图 / 前面板图，用于绘制电气平面布局图、机柜排布图时使用。流程为：检索官方外形尺寸与 CAD 或官方外形图 → 按官方产品图逐项测绘 → 按原图 1:1（mm）绘制带尺寸标注的正视图，并在对话内联渲染 + 输出 SVG/HTML 文件。触发词：发型号、找尺寸、CAD 文件、正视图、外形图、外形尺寸、电气平面布局、机柜布局、按原图绘制、不要偷工减料。
agent_created: true
---

# 电气元器件正视图（Component Front View）

## 目的

给定一个元器件型号，产出可直接用于电气平面布局图的**前面板正视图**：

1. 先查官方外形尺寸（W×D×H）与 CAD / 外形图；查不到 CAD 就按官方产品图测绘，按原图把每个可见特征画全，**不允许用空白矩形代替**。
2. 图纸以毫米为唯一单位（1 SVG 单位 = 1 mm，可 1:1 打印），标注外形尺寸与端口/安装定位尺寸。
3. **必须在对话里内联画出图形**（内联 SVG 渲染），同时落盘 SVG + 交互 HTML；只发文件不在对话里画图视为未完成。
4. 交 CAD 时**默认交 DWG**（AutoCAD 2013 / AC1027，mm，1:1）：先出 DXF 再 `scripts/dxf_to_dwg.py` 转 DWG，DXF 仅留作源文件。

## 工作流

### Step 1 判定型号与版本（先做，别跳）

- 解析输入：品牌、完整型号、可能的品类（如「交换机」「PLC」）。用户只给型号时，默认先查该品牌**中国官网基础型号**页面。
- 同名多版本是此类任务最大的坑，必须先判定并在交付物里写明：
  - 国内 / 海外版不同（例：TL-SF1005D 国内钢壳 96×64×23.6 mm，海外塑壳 103.5×70×22 mm）。
  - 商用版 / 工业级同名前缀（例：TL-SG2105P 商用 100×98×25 mm；TL-SG2105P 工业级 137×100×38 mm，导轨/壁挂）。
  - 硬件版本 V1/V2、新款/停产款外壳不同。
- 默认交付「基础型号（商用/国内官网主页面）」版本，同时在回复与图纸标题栏/页眉中**显著标注另一版本的存在与差异尺寸**，并告知用户可换版本重出；严禁把两个版本的尺寸或外观混在一张图里。
- 若型号查不到任何官方资料：直说查不到，列出尝试过的来源，请用户提供铭牌照片/尺寸或确认拼写，不要编造型号参数。

### Step 2 检索尺寸与 CAD（按优先级，详见 `references/search-sources.md`）

> **先找后画**：用户说「先在网站找、找不到再生成」时，按下面顺序实测官方 CAD（DWG/DXF/STEP 等任意格式，拿到后自行转 DWG，如 STEP→DWG 不可行则说明）；Software 实测结果与登录/拦截情况记入 `references/cad-conversation-notes.md` §3，10 分钟内拿不到就拿官方数据表尺寸自绘。
> **CAD 交付默认 DWG**；用户说「只给我 DWG」时目标目录只放 `.dwg`（中间 DXF/SVG 留临时目录，不进交付目录、不堆附件）。

1. 品牌中国官网规格参数页（TP-LINK 形如 `tp-link.com.cn/product_<id>.html?v=specification`），记录「尺寸 / 壳体尺寸」原文。
2. 官网 PDF 数据手册（TP-LINK 形如 `service.tp-link.com.cn/download/pdf/<id>.pdf`）；需要时用 `scripts/extract_pdf_images.py` 抽取 PDF 内嵌图。
3. 官方全球站、官方商城、授权分销商（立创商城、DigiKey、Mouser、贸泽）的 datasheet / 尺寸图。
4. CAD 库：GrabCAD、TraceParts、3D ContentCentral、PARTcommunity、立创 EDA 元件库、SamacSys、品牌官网下载中心（西门子、施耐德、ABB 等提供 DWG/STEP）。搜索词用「型号 + CAD / DWG / STEP / drawing / dimensions / 外形尺寸图」。
5. 官方产品图（判断外观与细节的唯一依据）：优先官网大图；其次 800×800 级别的官方产品图镜像（什么值得买商品库等）；再次经销商实拍图。至少收集 1 张正面/近正面图 + 1 张 3/4 视角图，落盘为 `output/<MODEL>/reference_*.jpg`。

### Step 3 处理 CAD（若找到）

- CAD 只作为**尺寸依据**，不直接把截图当交付物：读取外形轮廓、端口/安装孔/定位尺寸、单位与比例，换算成 mm 后仍按 Step 5 用 SVG 重绘并加中文标注。
- 若只有 3D（STEP 等）：取正投影视图核对轮廓与特征位置；无法本地转换时，用其标注尺寸 + 官方图测绘绘制。
- 多来源尺寸冲突时：以品牌官网规格页为准，其次官方 PDF，再次分销商；把冲突写进交付说明。

### Step 4 官方尺寸 + 参考图测绘（无 CAD 时）

详细方法与公式见 `references/measurement-guide.md`，要点：

- 用官方外形的宽 W、高 H 对参考图做归一化：正面面板宽像素 × 高像素 ↔ W × H mm，得到 sx、sy；x、y 分开换算。
- 用像素扫描（阈值/颜色/投影）量取：面板边界、显示区/端口框、每个端口开口与内腔、LED 中心与直径、丝印文字包围盒、支架/螺钉孔等。
- 标准件用标准几何校正：RJ45 触点 8 根、间距 1.02 mm；SFP 开口约 13.7×8.9 mm；USB-A 约 13.5×6 mm；直插端子常用间距 3.5/3.81/5.08/7.62 mm。
- 每个尺寸标注来源：官方值（正体数字）或测算值（标题栏注明「按官方产品图测算」，正文可加 ≈）。**绝不把测算值写成官方值。**

### Step 5 绘制规范（不要偷工减料）

**出图风格（2026-12-22 起，默认 = 外观版）**：未拿到官方 CAD 时，**照部件原图外观来画正视图**——以官方尺寸图的前视轮廓 + 官方产品图的真实外观为准（模板见 `references/style-template-appearance.png`，用户 2026-12-22 指定）：黑白线稿 + 继电器/铭牌用灰填充 + 型号蓝字 + 粗体端子号（IEC 大字、NEMA 小字）+ 圆角/安装槽/中心线等实际结构细节；`fvlib.build_sheet(..., mono=True)` 出黑白图纸；示例 `references/examples/rpm22bd_appearance.py`。**黑白符号版**（简化符号：全黑线稿+圆圈十字+圆角铭牌框衬线体型号）仅在用户明确要求「做成图一样式/黑白符号」时使用，见 `references/cad-conversation-notes.md` §2。完整规范见 `references/drawing-spec.md`。硬性要求：

- 坐标系：面板左上角为原点，x 向右、y 向下，1 单位 = 1 mm；SVG `viewBox` 以 mm 计，根元素 `width="…mm"` 保证 1:1 打印。
- 逐项画全原图可见特征：机身外轮廓与圆角、面板分色与边框、每个端口（屏蔽框、阶梯开口、内腔、触点、白色卡扣标记）、每个 LED（深色外圈 + 亮芯）、每处丝印（品牌 Logo、产品名、型号、端口编号、括号标线、功能标注）、散热孔、螺钉、端子、拨码等。**任何一项缺失都算偷工减料。**
- 文字忠实原图：品牌 Logo 用粗黑体并用 `textLength` 锁定宽度；英文用 Arial/Helvetica；中文注释用微软雅黑/苹方；字号按参考图字高换算（字号 ≈ 大写字母高 ÷ 0.72）。
- 尺寸标注放在面板外侧：总宽 W（上方）、总高 H（右侧）、端口/安装定位链式尺寸（下方）。链式尺寸求和必须等于总宽。
- 图纸外框 + 标题栏：型号、名称、视图（正视图·前面板）、比例 1:1、外形尺寸 W×D×H、数据来源、日期；下方写测算说明与「以实物复核」提示。
- 扁平矢量为主（实色 + 细明暗线），不依赖滤镜/模糊/外链字体，保证离线渲染一致。

### Step 6 产出与交付

1. **落盘**（目录 `output/<MODEL>/`）：
   - `<MODEL>_front-view.svg`：整张图纸（外框 + 正视图 + 尺寸 + 注释 + 标题栏），单位 mm。
   - `<MODEL>_front-view.html`：交互查看器，用 `scripts/wrap_viewer.py` 生成（缩放、1 mm 网格开关、导出 SVG、导出 PNG、打印 1:1）。
   - `<MODEL>_front-view.dwg`（CAD 主交付，默认）：ezdxf 生成 R2013 DXF（mm、1:1、分层 + 端口块 + 真实 DIMENSION）后，用 `scripts/dxf_to_dwg.py` 调 AutoCAD `accoreconsole.exe`（或 ODA File Converter）转 DWG；`<MODEL>_front-view.dxf` 保留作源文件。**用户未另说时只交 DWG**，并回读校验（见 `references/dxf-export.md`）。
   - `reference_*.jpg`：用过的官方产品图；`notes.md`（可选）：尺寸来源链接与测算记录。
2. **自检渲染**：用无头 Chrome/Edge 截图检查（见 `references/drawing-spec.md` 的验证命令），对照官方图逐项核对；发现问题改到过为止。
3. **对话内联**：用 `show_widget` 输出 680 宽的 SVG 简版（面板主体 + 总宽/总高 + 端口定位链式尺寸 + 一行注记），先于文字总结出现，让用户不打开文件也能看到图。
4. `present_files` 交付 HTML（优先）与 SVG，并附上参考图（可选）。
5. 回复正文写清：外形尺寸及来源、版本提醒（其他版本尺寸）、哪些数是官方值 / 哪些是测算值、端口与定位关键数。

### Step 7 多轮自检（交付前必须做完，发现问题回到对应步骤重画）

- 需求核对：型号、版本、视图（前面板正视图而非俯视/后视）、用途（平面布局定位）是否匹配。
- 数值核对：W×D×H 与官网原文一致；链式定位尺寸首尾闭合等于总宽；端口数量、类型、标号与官方参数一致；尺寸链与图形位置一致（按坐标反算）。
- 逻辑核对：端口左右顺序、编号方向、LED 与标注对应关系、括号覆盖的端口范围（如 PoE 1–4）、上联口位置与 3/4 图一致。
- 视觉核对：把渲染截图与官方图并排核对轮廓、比例、细节密度；确认文字不重叠、不被裁切、尺寸线不压图。
- 风险标注：版本歧义、测算尺寸、仅凭单张图推断的特征，必须在回复与标题栏里明示。

## 禁止事项

- 禁止未检索就凭记忆报尺寸；禁止编造型号不存在的参数或 CAD。
- 禁止混用同名不同版本的外形尺寸/外观。
- 禁止只画机身矩形或省略端口内腔、触点、LED、丝印、标号。
- 禁止只发文件不在对话里画图；禁止把测算值标成官方值。

## 资源

- `references/search-sources.md`：按品牌/品类检索外形尺寸、官方图、CAD 的路径与避坑。
- `references/measurement-guide.md`：参考图像素测绘步骤、公式与标准件尺寸表。
- `references/drawing-spec.md`：图形要素清单、配色/字体、图纸版式、渲染验证命令。
- `references/examples/tl-sg2105p.md`：已完成的 TL-SG2105P 全套实测数据、生成脚本与可复用结论。
- `references/dxf-export.md`：把正视图输出为 CAD（DXF→DWG）的分层规范、块/标注写法与文字适配要点。
- `references/cad-conversation-notes.md`：**对话复盘**（交付约定、出图风格（默认外观版）、官方 CAD 检索实况、技术坑、案例索引、空开数据备忘）。
- `references/style-template-appearance.png`：用户 2026-12-22 给的**外观版样式模板**（RXZE1/RXM2LB2B7 正视图）；`references/examples/rpm22bd_appearance.py`：外观版完整示例（RPM22BD+RPZF2：轮廓+安装槽+双排端子+灰填充继电器）。
- `scripts/fvlib.py`：双后端制图库（原语 → SVG 图纸 + ezdxf DXF；`build_sheet(mono=True)` 黑白图纸；`rect(rx=…)` 圆角矩形（DXF bulge 符号已修正，2026-12-22）；`text(rot=…)` 旋转文字；逐实体真彩色防止层色串色）。
- `references/examples/mono_symbols.py` / `breakers.py`：黑白符号版器件定义（NDR/LRD/RPM）与空开（iC65N/iC62N/组合行）示例；`references/examples/breakers.md`：空开案例数据与校验。
- `references/examples/tl-sg2105p_dxf.py`：DXF 生成脚本示例（ezdxf，可直接改写复用到其它型号）。
- `scripts/wrap_viewer.py`：把 SVG 图纸包成交互 HTML（缩放/网格/导出/打印）。
- `scripts/dxf_to_dwg.py`：DXF → DWG（自动找 ODA File Converter 或 AutoCAD accoreconsole；默认 R2013）。
- `scripts/extract_pdf_images.py`：从 PDF 数据手册抽取内嵌图片。
- `assets/viewer_template.html`：交互查看器模板（由 `wrap_viewer.py` 填充）。
