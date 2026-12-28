---
name: pdf-cn2en-eplan
description: 把中文 EPLAN / CAD 工程图纸类 PDF 原地替换为英文版（保版式、保矢量线、保位号）。当用户要求「把 PDF 里的中文转成英文」「图纸汉译英」「电气原理图英文化」，且 PDF 由 EPLAN/PDFlib 导出、含大量旋转文字与元件位号时使用。产出为可交付的英文 PDF，而非纯文本翻译。
agent_created: true
---

# PDF 中文 → 英文 保版式原地替换（EPLAN 图纸类）

## 适用与不适用

**适用**：EPLAN / AutoCAD 等导出的工程图 PDF（特征：单内嵌子集字体如 SimSun、Type0/Identity-H、含 0°/45°/90°/135°/180° 旋转标注、大量 ASCII 位号如 `KA2` `I0.0` `4WE6J-24`、矢量线条十万级）。

**不适用**：一般排版文档（Word 导出、论文、图文混排）。那类直接走 `pdf` / `pdfkit-py` skill 的文本替换更简单。

**核心诉求**：用户要的是**能直接替换原件交差的英文图**，不是一段翻译文本。所以必须原地替换，且不能破坏线条、符号、位号、PLC 地址。

## 环境

```bash
PY="C:/Users/20504/.workbuddy/binaries/python/envs/default/Scripts/python.exe"
# PyMuPDF 若未装：
"$PY" -m pip install -i https://pypi.tuna.tsinghua.edu.cn/simple pymupdf
# bash 里 ls/head 报 command not found 时，前置 PortableGit：
export PATH="/c/Users/20504/.workbuddy/binaries/PortableGit/versions/1.2.0/usr/bin:$PATH"
```

用 `import pymupdf as fitz`（`import fitz` 会打弃用警告）。

## 执行流程

### 1. 探明字体与文字方向
```python
for f in doc[0].get_fonts(): print(f)            # 确认是否单内嵌子集字体
for l in page.get_text("dict")["blocks"][..]:    # 看 line["dir"]
```
`dir` 归一化后通常是 `(1,0)` `(0.707,-0.707)` `(0,1)` `(-0.707,0.707)` `(-1,0)`。

### 2. 提取全部中文 span，建词表
```python
python - <<'PY'
import pymupdf as fitz, re, json
HAN=re.compile(r'[\u3400-\u4dbf\u4e00-\u9fff]')
seen={}
for p in range(doc.page_count):
    for b in doc[p].get_text("dict")["blocks"]:
        if b.get("type")!=0: continue
        for l in b.get("lines",[]):
            for s in l["spans"]:
                t=s["text"]
                if HAN.search(t): seen[t]=seen.get(t,0)+1
print(len(seen))
PY
```
**词表 key 必须用原始 span 原文**（含前后空格也算），因为匹配是精确匹配。跑一次拿到 `missing` 列表再补全，直到 `未收录=0`。

词表拆三个文件，别混在一起：
| 文件 | 内容 |
|---|---|
| `glossary.py` | `DICT = {中文: 英文}` 主表；**结尾追加** `from glossary_extra import EXTRA; DICT.update(EXTRA)` |
| `glossary_extra.py` | `EXTRA = {...}` 按图纸批次增补（每接一册新图就加一段） |
| `glossary_short.py` | `SHORT = {...}` 仅空间不足时才用的缩写（见「短名回退」） |

**缩写原则**（工程图格子窄，长英文必爆框）：标题栏一律用行业缩写 —— `校对→Chk.` `审核→Appr.` `修改→Rev.` `替换→Repl.` `替换人→Repl. by` `原始项目→Src. Project` `部件汇总表→Parts List` `连续编号→Item No.`。品牌名保留原样或短写（`施耐德→Schneider`、`明纬→Mean Well`）。

### 3. 跑引擎
```bash
"$PY" scripts/translate_pdf.py SRC.pdf OUT.pdf --report rep.json
```
输出行会给出：`替换=N  未收录=n  回填位号=m  超框=k`。**目标是 未收录=0 且 超框=0**。

### 4. 质检（必做）
```bash
"$PY" - <<'PY'
import pymupdf as fitz, re
HAN=re.compile(r'[\u4e00-\u9fff]'); FW=re.compile(r'[，。、；：？！（）【】《》]')
for src,dst in pairs:
    a=fitz.open(src); b=fitz.open(dst)
    assert a.page_count==b.page_count
    han=fw=0; ds=dd=0
    for i in range(b.page_count):
        t=b[i].get_text("text"); han+=len(HAN.findall(t)); fw+=len(FW.findall(t))
        dd+=len(b[i].drawings()); ds+=len(a[i].drawings())
    print(f"{dst}: 残留汉字={han} 残留全角={fw} 矢量 {ds}->{dd}")
PY
```
四项全过才算完：页数一致 / 残留汉字=0 / 残留全角标点=0 / 矢量图元数保留（`dd >= ds*0.98`）。

### 5. 词表保真审计（必做）
自己写词表时最容易犯的错：把 key 里的非中文字符也顺手改了（数字、`/`、`+`-`、引脚号），导致译文与原图不一致。跑一遍骨架审计：

```python
HAN=re.compile(r'[\u3400-\u4dbf\u4e00-\u9fff]')
skel=lambda t:"".join(c for c in t if not HAN.match(c) and not c.isspace())
subseq=lambda a,b:(lambda it:all(c in it for c in a))(iter(b))
for zh,en in DICT.items():
    if not subseq(skel(zh), skel(en)): print(zh,"->",en)
```
判读规则：
- **真问题**：数字/引脚号/`+`-`极性符号 被丢改（例：`24V-/ALM-` 被写成 `24V- ALM-`，斜杠丢了）→ **必须改回**。
- **可接受**：全角括号 `（）`→`()`、品牌中英对照的 `/` 归并（`Omron/欧姆龙→Omron`、`施耐德/Schneider→Schneider`）、`φ→Ø`。

同理可用它交叉校验成品：把源与译的 ASCII 标识符集合做差集，**逐条查坐标/上下文**，绝大多数是「中文原先把 token 截断、改英文后字母续上」造成的分词边界假象，不是真丢失。


## 三个必须知道的坑

### 坑 1（致命）：`apply_redactions` 每页只能调一次
EPLAN/PDFlib + Type0 子集字体的 PDF，第二次调用 `apply_redactions` 会让**页面存留文本的坐标整体平移**（实测 `'13'` 从 `x=92.4` 漂到 `x=103.9`），版面立刻错乱。
→ 所有擦除必须**合并成一次**：先收集全部待擦 span → 一次性 `add_redact_annot` → 一次 `apply_redactions`。回填/写入阶段**绝不能再擦**。

### 坑 2（致命）：不能用轴对齐 bbox 擦除
45° 相邻行在轴对齐意义下天然互相重叠，按 span 的 `bbox` 加矩形 redact 会连带删掉旁边行上的位号（`KA2`/`I0.0`/`4WE6J-24`）。
→ 必须按**字符**生成「沿书写方向的旋转四边形」：以字符中心为心，沿 `dir` 与法向各取 `k*size`（k≈0.60），用 `fitz.Quad` 加 annot。见 `char_quads()`。

### 坑 3：`morph` 锚点必须是文字原点
`fitz.TextWriter.write_text(page, morph=(POINT, MATRIX))` 里 POINT 是**旋转绕点**。传 `(0,0)` 会让 45° 文本飞出页面。
→ 用 `fitz.Point(*span["origin"])`。矩阵用 `fitz.Matrix(dx, -dy, dy, dx, 0, 0)`；写成 `Matrix(dx, dy, -dy, dx,..)` 会镜像/倒置。

## 擦除后的位号回填（自查容错）
擦完做一次差分，补救误删：
1. `char_index(page)`：把擦除后页面现存字符按 `(字符, round(x0), round(y0))` 建集合。
2. 对每个**不该改**的 span，用 `span_present()` 检查其字符是否都在原位（容差 1pt）。
3. 丢失的直接用 `write_span()` 按原位原字号回填（字号 floor 0.80），**不要再 redact**。

本项目的实测结果：齿轮箱 27 个、液压油缸 79 个位号被回填后完全复位。

## 字号自适应

英文通常比中文长，靠三重约束定可用宽度：
- `avail`：同方向同行内到下一个 span 的间距（`compute_avail`）
- `corr`：走廊判据（见「符号避让」）
- `LEN_CAP=1.80`：不超过原中文估算宽度的 1.8 倍

`allow = min(avail, corr, cap)`，再交给 `fit_metrics()` 拆成 **(k, size)** —— k 为水平压缩、size 为字号，见「真相 5」。
下限：字号 ≥ `max(3.2, 0.62*orig)`、k ≥ 0.78。
**只看 `size/orig` 统计还不够**，必须同时统计 k，否则会误判"没缩放"（本项目就因此先得出了错误的乐观结论）。

## 符号避让（v3 核心，改这条前先读完整段）

用户说「英文不要遮挡电气符号」时，**不要**理解成「英文不能碰任何一条线」——那会把字挤到 20pt 出头直接放不下。这是最容易走错的一步。

### 真相 1：EPLAN 的标签本来就压在导线上

原图里中文标签本身就和导线交叠（正常画法，用户认可）。所以「零交叠」是个比原图更苛刻的标准。

**正确判据**：搜索障碍从 `t = 原中文自身延伸长度(ext)` 之后开始。
即英文**可以沿用原中文已压住的那根线**，但绝不允许越过其后遇到的第一个障碍。
→ 英文覆盖范围 ≤ 原中文覆盖范围 + 到下一障碍的自由空间，几何上不可能产生新增遮挡。

```python
# 障碍 t 区间 [ta, tb]；只统计 tb > ext 的，进入点取 max(ta, ext)
if tb <= ext: continue
hit = ta if ta > ext else ext
best = min(best, hit)
allow = best - LEAD_K * size      # LEAD_K=0.08
```

**⚠️ `ext` 必须取"实际字宽"，不能用字符 bbox 延伸。**
中日韩字形的 bbox 比字宽宽约 **17%**（实测 3 字 7.65pt：bbox 延伸 26.79，实际字宽 22.95）。多出的 ~3.8pt 会把紧邻的符号误判成"原中文已压住"而跳过，英文就长过去把符号压了（实测 `三色灯→Signal Tower` 的 `Tower` 被蓝色触头与竖线穿过，深度 16.5pt）。

```python
ink_ext = min(span_extent(s), cjk_len(raw, s["size"]))   # 基线用这个
corr = avail_len(index, ..., after=ink_ext, ...)
```
修正后同一处自动回退为 `Sig. Tower` 并停在导线之前；整册 E 由 37 处实际擦边降到 5 处、最深由 16.5pt 降到 1.6pt。
代价：可用空间变紧，最低字高从 0.775 降到 0.732 —— **宁可略小，不可压符号**。

### 真相 2：必须把「其他文本」也当障碍

实测同一水平行 `y=271.4` 与 `y=272.9` 只差 **1.5pt**，而 7.65pt 和 5.53pt 文字的墨迹带分别是 ±6.5 / ±4.3 → **天然重叠**。只把矢量线当障碍，英文会横穿相邻行的位号。

做法：页面所有文本按墨迹带 `(-0.80, +0.22)*size` 生成 4 条边，加入障碍集。
**关键细节**：障碍要带 `owner` 标记（文本 span 的序号），算自身走廊时跳过自己的 4 条边，否则会自我阻挡（`tb == ext` 恰好等于 `after`，边界上极易误判）。

### 真相 3：平行线要和非平行线分开判

实测框线位于基线上方 `1.11*size`、下方 `0.37*size` 处 —— **不遮字形**（文字正常坐在框线之间）。若一视同仁，标题栏里每个字都会被框线卡死。

| 线段类型 | 判定带 | 说明 |
|---|---|---|
| 平行（\|角\|<10°） | `(-0.60, +0.18)*size` | 框线/页框；只有穿过字形核心带才算障碍 |
| 非平行 | `(-0.85, +0.25)*size` | 真·电气符号，宁可保守 |

### 真相 4：短名回退 —— 但判据别写错（曾写成死代码）

有些标签的空间恰好只够原中文宽度，完整英文压到缩放下限也放不下。别硬压字号（会不可读），要用**短名回退**。

**⚠️ 下面这个写法是错的，曾让短名功能 100% 失效**（全表 0 次命中）：
```python
# 错误示例：fit_size 已把字号夹到 0.62 下限，再问"这个夹过的字号放得下吗"——
# 答案恒为"放得下"（因为夹过的字号本来就是按放得下算出来的），短名分支永不执行
def choose_name(raw, en_full, allow, orig):
    size_full = fit_size(en_full, allow, orig)
    if FONT.text_length(en_full, fontsize=size_full) <= allow + 0.1:
        return en_full, False           # ← 几乎恒走这里
    ...
```

正确判据是**"字号保不住多少"**，而不是"放不放得下"：
```python
def choose_name(raw, en_full, allow, orig, prefer=0.92):
    _, size_full = fit_metrics(en_full, allow, orig)
    if size_full >= prefer * orig - 1e-9:      # 完整名能保住 92% 字高 → 用完整名
        return en_full, False
    alt = SHORT.get(raw)                       # SHORT = {中文: 缩写}
    if alt:
        _, size_alt = fit_metrics(alt, allow, orig)
        if size_alt > size_full + 0.10:        # 短名至少多保住 0.1pt 才值得换
            return alt, True
    return en_full, False
```

四个必须踩到的细节：
1. **阶段 3 要重判一次**。回填位号、已写英文都会让可用宽度变小；只在阶段 1 判短名会漏掉大量该用短名的条目（实测漏判率 > 50%）。写成 `en, short = choose_name(raw, en_full, a_fin, size)`。
2. **短名表也要过骨架审计**（数字/型号/极性符号不能丢）。
3. **清理死条目**：短名若与主词典完全同名则永不生效，属于噪音，建完后跑一遍比对删掉。
4. 缩写体系要成族：`R/L`=右/左、`Cyl.`=油缸、`Trav.`=横移、`Lift`=升降、`Det.`=检测、`PB`=按钮、`+Limit/-Limit`=正/负限位、`Extend/Retract`=伸出/缩回、`Hyd.Sta.`=液压站。别东一个西一个。

### 真相 5：窄格别只压字号，要用「字符宽度系数」（EPLAN 原生做法）

排查"排版不整齐"时先量化，不要凭感觉。实测窄格的可用宽度只有 **3～11 个拉丁字符**（原中文 2～6 字宽），任何有意义的英文都放不下；纯压字号会把 8pt 压到 4.75pt（62%），于是**同一表格行里一格 10.63pt、邻格 8.01pt** —— 这才是用户说的"排版问题"。

EPLAN 自己解决这个问题用的是 **字符宽度系数（width factor）**：**沿书写方向水平压缩，字高不变**。视觉上远好于一格高一格矮。

```python
def fit_metrics(text, allow, orig, K_MIN=0.78, SHRINK_FLOOR=0.62, COND_START=0.95):
    W = FONT.text_length(text, fontsize=orig)
    if W <= 0 or allow <= 0: return 1.0, orig
    req = allow / W
    if req >= 1.0:      return 1.0, orig              # 原尺寸放得下
    if req >= COND_START: return 1.0, orig * req      # 略紧：只轻微缩放，不动字形
    r = max(SHRINK_FLOOR, min(1.0, req / K_MIN))      # 先把宽度压到 K_MIN
    k = req / r                                       # 再压字号
    return k, orig * r
```

写入时把 `k` 乘进 morph 矩阵的书写方向列（**只动第一列，第二列不动**）：
```python
def write_span(page, span, text, size, k=1.0):
    dx, dy = span["dir"]
    mat = fitz.Matrix(k*dx, -k*dy, dy, dx, 0, 0)      # k 只作用于沿书写方向
    tw = fitz.TextWriter(page.rect, color=col)
    tw.append(fitz.Point(*span["origin"]), text, font=FONT, fontsize=size)
    tw.write_text(page, morph=(fitz.Point(*span["origin"]), mat))
```

**隔离验证过**（务必自己复验一次，别信直觉）：12pt `"Cabinet Terminal Block"`，k=1.00/0.85/0.78/0.65/0.55 → 实测宽度 124.03/105.43/96.74/80.62/68.22（逐一吻合理论值），而**墨迹高度恒为 16.49pt 不变**。

实测收益（同一批 515 条替换）：字高 p10 从 0.753→**0.971**，最小从 0.621→**0.803**，字高 <90% 的条目从 **94→9**，字高 100% 的条目 381→450。典型：`柜内接线端子` 62%→**100%**、`4级断路器` 65%→**100%**、`接近开关` 62%→**100%**。

> 组合拳顺序：先试完整名 → 保不住 92% 字高就换短名 → 再上宽度系数 → 最后才压字号。下限：`k ≥ 0.78`（极限 0.60）、字号 ≥ `0.62*orig`。

### 性能：必须上网格索引

障碍集 = 图元线段（单页可达 8000+） + 文本边（约 4×span 数）。若每个文字都遍历全集，一册要跑几分钟。用 40pt 网格分桶 + AABB 查询 + 超长线段（页框）单独放 `long` 列表：

```python
class SegIndex:            # add(seg, owner) / add_many / query(x0,y0,x1,y1)
    ...
    if (cx1-cx0+1)*(cy1-cy0+1) > 600: self.long.append(s); return
```

查询盒由「原点 + 沿方向 maxlen、法向 ±0.85*size」的 4 个角算出。加了索引后一册从分钟级降到 **8~19 秒**。


## 误报识别（别被吓到）
质检脚本若按「同一字符出现多次」判重复，会把**正常独立标注**误报成重复。判据是**坐标**：同一字符出现在不同 x/y 即为各自独立的标注（例如端子排同排 13 个 `4`，x 从 96 排到 1145）。必须输出坐标再下结论，不要只报计数。

报告里的 `over` 是**数值**（`need - avail`），过滤必须用 `over > 0.1`；用真值过滤会把所有负值（即正常有富余的项）也算进去，造成假警报。

### 「新增遮挡」检验的判据（极易写错）

独立质检要从成品反读，判据必须是**障碍进入点落在 `[原中文足迹 ext, 英文长度 en_len)` 内**：

```python
# 正确
for (ta, tb) in band_intervals(...):        # ta=进入点, tb=离开点
    if ext - 0.2 <= ta < en_len: 违反      # 英文越过了原中文没到过的地方
```

**写错过一次**：一开始写成「取与窗口 `(ext, en_len)` 相交的线段」，当 `ext > en_len`（英文比中文短）时窗口为空，判据 `if tb <= t_lo or ta >= t_hi: continue` 对空窗口恒为假 → **全部线段都被算进来**，一次性误报 32/43 处。改对了之后是 0。

记住：英文 **短于**原中文足迹是**正常且安全**的（说明它收在中文原有范围内），不要报成问题。真正要报的只有「英文比中文长、且长出去的那段碰到了新障碍」。

### 与之配套的交叉校验（都做过，都值得保留）

- **落位配对**：遍历源的中文 span，在成品里按「原点 ±1.2pt 且方向差 <0.02」找对应译文，能找到即证明无错位。实测 505/505、511/511、808/808 全中。
- **方向分布**：按 `(round(dir,3))` 计数，源里出现的每个方向在成品里都应存在且不少于源。这一条能抓出矩阵符号写错导致的镜像/倒置。

---

## 质检工具本身的 7 个度量陷阱（每一个都曾给出错误结论）

**这一节是踩坑成本最高的部分。独立质检必须自己写，但"独立"不等于"正确"——量错了比不量更危险，因为它会给出虚假的安心。**

### 陷阱 1（最恶劣）：对不存在的 key 做 `.get()` 兜底 → 静默吞掉错误

```python
sh = sorted(x["new_size"] / x["old_size"] if x.get("old_size") else 1.0 for x in rows)
```
实际字段名是 `orig_size`，`x.get("old_size")` 返回 `None`（假值）→ 表达式直接落到 `1.0` → **每一行都算出 1.0**，输出"全部 1.000、零缩放"的漂亮结论，与事实（最小 0.621、94 条 <90%）完全相反。
→ 教训：统计脚本里**不要给核心字段做假值兜底**；先用 `rows[0].keys()` 打一遍真实字段名，或直接 `x["orig_size"]` 让 KeyError 炸出来。

### 陷阱 2：字体 bbox 高度 ≠ 墨迹高度，且西文/中文系数不同

Helvetica 的 bbox 高 = **1.374 × 字号**（`Font("helv").ascender=1.0750, descender=-0.2990`），而内嵌中文字体 bbox 高 ≈ **1.0 × 字号**。
→ 直接比较两者 bbox 高会得到"英文长高了 37%"的假象。**4× 光栅实测**真实墨迹带 = `(-0.732, +0.213) × 字号`（相对基线）。
→ 更关键：**判定"这段字是谁写的"要看字体名**。本工具写的英文一律 Helvetica；原图文字用内嵌子集字体。据此分别取带，否则旋转的原图大字（如竖向 `HCFA`）会算出无意义的墨迹带。

### 陷阱 3：旋转文本的轴对齐 bbox 会外扩 → 长度虚高

45° 文本按「bbox 角点投影」量长度会多算 `0.687 × 字号`（实测 113.04 vs 真值 106.2）。
→ 改用「**字符原点链 + 末字符步进**」：`ext_chain = (last.origin - first.origin)·dir + advance_last`，其中 `advance_last` 用最后两个字符原点之差求。水平文本则角点投影即精确。
→ 稳妥做法：`ext = min(角点投影, 原点链)`，两种朝向都准。

### 陷阱 4：PDF 报告的字号是**几何平均**，不是真字号

写了 morph 压缩后，PDF 里读回的 `span["size"]` = `真字号 × √k`（实测 k=0.85 时 12pt 报成 11.06 = 12×√0.85）。
→ 反解真实垂直字号：设 `r`=报告字号、`ext`=实测着墨长度、`W1`=每点宽，则
`r = size_v·√k` 且 `ext = size_v·k·W1`，联立得 **`size_v = r² / (ext / W1)`**。
（校验：报告 8.762 → 解出 9.92，与引擎一致。）
→ 千万别拿报告字号直接当字高用，否则会漏判遮挡（带偏窄）。

### 陷阱 5：旋转矩形的"坐标系内 AABB"会假报重叠

把相邻文字的四角投到目标文字局部坐标系再取 min/max 框，会把 45° 相邻文字**放大**，假报一堆互压（实测 58 处）。
→ 用 **SAT 分离轴**精确判定两个旋转四边形是否相交，并返回最小重叠深度；只报 `depth > 0.5pt`。残留量 58 → 17。

### 陷阱 6：模块级循环里的局部变量名覆盖文件句柄

质检脚本在主循环里写了 `a, b = X - s["ox"], Y - s["oy"]`，而 `a` / `b` 正是两个 `fitz.Document` → 下一轮 `b[pno].get_text()` 直接 `TypeError: 'float' object is not subscriptable`。
→ 主循环里的临时变量用 `uu, vv` 之类，别用单字母。

### 陷阱 7：把"英文比中文短"报成问题

英文**短于**原中文足迹是**正常且安全**的（说明它收在中文原有范围内）。
→ 真正要报的只有「英文比中文长、且长出去的那段碰到了新障碍」。判据必须带容差（`< en_len - 0.35`），因为引擎会把英文填到走廊极限，下一个障碍的进入点在浮点意义上恰好等于英文长度，容易被算成越界。

### 判定残差是"真缺陷"还是"擦边"：一定要目视

数字上有残差时，**别在几何上空推**，直接渲染放大图看。本项目渲染 `output/shots/` 后确认：
- 17 处 E 残差全是英文末梢擦到框线，且该线在原中文足迹内已存在 → 目视无可见缺陷。
- 17 处 F 残差全在 PLC 页：英文**降部**（`p`/`g`）比中文方块字下缘低 `0.09×字号`，碰到下方灰色地址 `I0.0`。**渲染源文件同区域对照**后发现原中文与这些地址本来就紧贴 → 属继承性紧凑，非新缺陷。

→ 结论：**"源文件同位置本来就这样"是判断是否属新缺陷的决定性证据，务必渲染源文件对照图**。

## 「字母重叠」的两类成因（用户最容易投诉的一项）

用户说"字母重叠"时，**不要只查英文和符号**。实测一次全对全检测（任意两段文字墨迹矩形做 SAT）就分出两类完全不同的病因，必须分别处理。

### 病因 A（严重）：残留片段 + 整串回填 = 实心叠印

擦除中文时，相邻 ASCII 长串（型号/位号）会被连带截掉一部分；旧的回填逻辑"发现整串不完整 → 整串重写"，于是**残留前缀与重写的全文叠在一起**：

| 实测 | 叠印 | 深度 |
|---|---|---|
| p11 | `GSE6` + `GSE6-P1211` | 6.75pt |
| p11 | `E2B-M12LS` + `E2B-M12LS04-WZ-B1/B2` | 6.69pt |
| p10 | `.5Ω` + `7.5Ω` | 6.14pt |

**修法：差分回填** —— 逐字比对现存字符，**只补写真正丢失的字符**；只有整串全丢才整串重写。

```python
missing = [c for c in s["chars"] if not char_present(c, idx)]
if len(missing) == len(s["chars"]):
    write_span(page, s, s["nf"], s["size"])   # 整串都没了
elif missing:
    write_chars(page, s, missing)             # 只补缺失
```

**关键细节**：逐字回填时 `morph` 的支点必须是**该字符自己的原点**，不能是整串原点 —— 否则 morph 会把按绝对坐标给出的字符位置再旋转一次，字符被甩到别处（实测量产出了更糟的 8.89pt 重叠）。

**进一步（推荐）**：若缺失部分正好是"尾部连续段"，不要逐字写，而是**把这段作为一整串写在残留前缀末端**。
原因：回填用 Helvetica，而原文是 SimSun，两者字宽不同；逐字按原原点写会在接缝处轻微相撞
（实测 `D`+`4V-8112Z`、`X`+`B2BS542C` 各 3.37pt）。

```python
tail_run = all(pres[:first]) and not any(pres[first:])
if tail_run:
    t = 前缀末字符 bbox 沿 dir 的最大投影
    start = (ox + t*dx, oy + t*dy)
    write(整段文本, start, morph=(start, mat))    # 一次写出，字距自然
else:
    write_chars(...)                              # 非连续缺失才逐字
```

### 病因 B：邻行文字被降部压到

英文降部（`p`/`g`/`y`）比中文方块字下缘低约 `0.09×字号`。走廊算法只约束**沿书写方向**，从不约束垂直位置，所以在行距极紧处（实测标签与下方 PLC 地址仅 7pt 行距）必然压到下行。

**修法：垂直避让** —— 写入前在原基线上下试探 ≤0.36em（步长 0.03em），取第一个"既不压文字也不压线"的位置；优先向上（负 p 方向）。

```python
for dlt in [0.0] + [s*m for m in (0.03,0.06,...,0.36) for s in (-1,1)]:
    cx, cy = ox0 + dlt*size*nx, oy0 + dlt*size*ny
    if text_conflict(cx,cy,...): continue
    if avail_len(index,cx,cy,...,after=0.0) < L - LEAD: continue   # 移过去会被线穿
    break
```
实测 52/563 条微移，最大 2.30pt；其余 529 条仍精确落在原原点。**注意此时质检的落位容差要放到 ≥4.5pt，并把"精确/微移"分开统计**，否则会误报"未定位"。

### 判定"是不是我们造成的"：把同一个检测跑在源文件上

输出里有 33 处原图↔原图重叠，源文件同样有 53 处、最大深度同为 **3.37pt** → 属源图既有，不是回归。
**"同一检测跑源文件"是区分"新缺陷"与"继承缺陷"的唯一可靠办法**，比逐处目视快得多。

---

## 输出规范
文件命名 `<中文名>_EN.pdf`，放 workspace 的 `output/` 目录，最后用 `present_files` 交付，并在回复里说明：替换条数、残留汉字为 0、位号/矢量线保留情况、以及需要人工复核的点。
