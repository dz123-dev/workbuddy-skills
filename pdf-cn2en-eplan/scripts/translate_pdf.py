# -*- coding: utf-8 -*-
"""
EPLAN 原理图 PDF 中文 -> 英文 保版式替换引擎 v3.1（符号避让 + 文本互斥）

设计要点（这一版专门解决"英文压住电气符号"）
------------------------------------------------------------
1) 障碍物 = 页面全部矢量线段（导线/符号轮廓/框线） + 页面上**所有其他文本**的墨迹框。
   文本也必须是障碍，否则英文会横穿相邻行的位号（实测 y=271.4 与 y=272.9 两行
   仅差 1.5pt，墨迹带天然重叠）。

2) 关键判据 —— 用「原中文自身压线」作为既成事实基线：
   EPLAN 的标签本来就压在导线上（原图如此，属正常）。若严格要求英文不碰任何线，
   就会被挤到 20pt 出头而放不下 —— 这是上一版误判的根因。
   故搜索障碍时从 t = orig_len（原中文自身沿书写方向的延伸长度）之后开始算，
   即：**英文可以沿用原中文已压的线，但不得越过其后遇到的第一个障碍**。
   这样英文的覆盖范围 ≤ 原中文覆盖范围 + 到下一个障碍的自由空间，
   几何上保证不产生新的遮挡。

3) 平行/非平行分带：平行于书写方向的线段多为表格框线（实测在基线上方
   1.11*size、下方 0.37*size 处，不遮字形），仅当穿过字形核心带时才算障碍；
   非平行线段是电气符号，用更宽的带判定（宁可保守）。

4) 除自环规避外，其余沿用 v2 已验证机制（勿改）：
   apply_redactions 每页仅一次；旋转字符四边形擦除；morph 锚点=文字原点；
   擦除后差分并回填被误擦位号（回填件亦登记为障碍）。
"""
import sys, os, re, math, json, argparse
sys.stdout.reconfigure(encoding="utf-8")
import pymupdf as fitz
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glossary import DICT
try:
    from glossary_short import SHORT
except ImportError:
    SHORT = {}

HAN = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")
FONT = fitz.Font("helv")

PUNCT = {
    "：": ":", "，": ",", "。": ".", "、": ",", "；": ";", "？": "?",
    "！": "!", "（": "(", "）": ")", "／": "/", "　": " ", "－": "-",
    "＝": "=", "＋": "+", "％": "%", "＊": "*", "【": "[", "】": "]",
    "《": "<", "》": ">", "～": "~", "—": "-", "–": "-",
}
FULLPUNCT = re.compile("[" + "".join(re.escape(k) for k in PUNCT) + "]")

SHRINK_FLOOR = 0.62
K_MIN = 0.78          # 字符宽度系数下限（水平压缩，保持字高）—— EPLAN 原生做法
K_ABS_MIN = 0.60
COND_START = 0.95     # 收缩量小于 5% 时只轻微缩放，不做字形压缩
NAME_PREFER = 0.92    # 完整名若能保住 92% 高度就用完整名，否则考虑短名
ABS_MIN_SIZE = 3.2
GAP = 0.6
CELL_PAD = 1.0
LEN_CAP = 1.80
QUAD_K = 0.60
PAR_DEG = 10.0
LEAD_K = 0.08
RULE_BAND = (-0.60, 0.18)
SYM_BAND = (-0.85, 0.25)
INK_BAND = (-0.80, 0.22)
GRID = 40.0


def normalize_punct(t):
    return FULLPUNCT.sub(lambda m: PUNCT[m.group(0)], t)


def dir_of(line):
    d = line.get("dir", (1.0, 0.0))
    x, y = float(d[0]), float(d[1])
    n = math.hypot(x, y) or 1.0
    return (round(x / n, 4), round(y / n, 4))


def mat_for(d):
    dx, dy = d
    return fitz.Matrix(dx, -dy, dy, dx, 0, 0)


def cjk_len(text, size):
    han = sum(1 for ch in text if HAN.match(ch))
    return size * (han * 1.0 + (len(text) - han) * 0.55)


# ------------------------------------------------------------------ 采集
def collect(page):
    spans = []
    for b in page.get_text("rawdict").get("blocks", []):
        if b.get("type") != 0:
            continue
        for l in b.get("lines", []):
            dv = dir_of(l)
            for s in l.get("spans", []):
                chars = s.get("chars") or []
                if not chars:
                    continue
                txt = "".join(c["c"] for c in chars)
                if not txt.strip():
                    continue
                ox, oy = chars[0]["origin"]
                spans.append({
                    "text": txt, "origin": (ox, oy), "dir": dv,
                    "t": dv[0] * ox + dv[1] * oy,
                    "perp": round(-dv[1] * ox + dv[0] * oy, 1),
                    "bbox": tuple(s["bbox"]), "size": s["size"],
                    "color": s["color"], "chars": chars, "nf": txt.strip(),
                })
    return spans


def span_extent(span):
    """span 沿书写方向的延伸长度（从首字符原点起算）"""
    dx, dy = span["dir"]
    ox, oy = span["origin"]
    best = 0.0
    for ch in span["chars"]:
        x0, y0, x1, y1 = ch["bbox"]
        for px, py in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
            v = (px - ox) * dx + (py - oy) * dy
            if v > best:
                best = v
    return best


def drawing_segments(page):
    segs = []
    for dr in page.get_drawings():
        for it in dr.get("items") or []:
            k = it[0]
            if k == "l":
                a, b = it[1], it[2]
                segs.append((a.x, a.y, b.x, b.y))
            elif k == "re":
                r = it[1]
                x0, y0, x1, y1 = r.x0, r.y0, r.x1, r.y1
                segs.append((x0, y0, x1, y0)); segs.append((x1, y0, x1, y1))
                segs.append((x1, y1, x0, y1)); segs.append((x0, y1, x0, y0))
            elif k == "qu":
                q = it[1]
                pts = [q.ul, q.ur, q.lr, q.ll]
                for i in range(4):
                    a, b = pts[i], pts[(i + 1) % 4]
                    segs.append((a.x, a.y, b.x, b.y))
            elif k == "c":
                a, b, c, d2 = it[1], it[2], it[3], it[4]
                segs.append((a.x, a.y, d2.x, d2.y))
    return segs


def rect_edges(ox, oy, dx, dy, t0, t1, p_lo, p_hi):
    nx, ny = -dy, dx
    c = [(ox + t * dx + p * nx, oy + t * dy + p * ny)
         for t, p in ((t0, p_lo), (t1, p_lo), (t1, p_hi), (t0, p_hi))]
    out = []
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        out.append((a[0], a[1], b[0], b[1]))
    return out


class SegIndex:
    """网格索引，避免每个文字都遍历上千条线段"""

    def __init__(self, cell=GRID):
        self.cell = cell
        self.grid = {}
        self.long = []

    def add(self, seg, owner=-1):
        x1, y1, x2, y2 = seg
        s = (x1, y1, x2, y2, owner)
        cs = self.cell
        cx0 = int(math.floor(min(x1, x2) / cs)); cx1 = int(math.floor(max(x1, x2) / cs))
        cy0 = int(math.floor(min(y1, y2) / cs)); cy1 = int(math.floor(max(y1, y2) / cs))
        if (cx1 - cx0 + 1) * (cy1 - cy0 + 1) > 600:
            self.long.append(s)
            return
        for cx in range(cx0, cx1 + 1):
            for cy in range(cy0, cy1 + 1):
                self.grid.setdefault((cx, cy), []).append(s)

    def add_many(self, segs, owner=-1):
        for s in segs:
            self.add(s, owner)

    def query(self, x0, y0, x1, y1):
        cs = self.cell
        out = list(self.long)
        for cx in range(int(math.floor(x0 / cs)), int(math.floor(x1 / cs)) + 1):
            for cy in range(int(math.floor(y0 / cs)), int(math.floor(y1 / cs)) + 1):
                v = self.grid.get((cx, cy))
                if v:
                    out.extend(v)
        return out


def query_box(ox, oy, dx, dy, lo, hi, maxlen):
    nx, ny = -dy, dx
    xs = []; ys = []
    for t in (0.0, maxlen):
        for p in (lo, hi):
            xs.append(ox + t * dx + p * nx)
            ys.append(oy + t * dy + p * ny)
    return min(xs), min(ys), max(xs), max(ys)


def avail_len(index, ox, oy, dx, dy, size, after, maxlen, owner):
    """从 t=after 起，沿书写方向的首个障碍距离（已扣起始留白）；1e9 表示无阻碍"""
    par = math.radians(PAR_DEG)
    qb = query_box(ox, oy, dx, dy, SYM_BAND[0] * size, SYM_BAND[1] * size, maxlen)
    best = 1e9
    rlo, rhi = RULE_BAND[0] * size, RULE_BAND[1] * size
    slo, shi = SYM_BAND[0] * size, SYM_BAND[1] * size
    for x1, y1, x2, y2, own in index.query(*qb):
        if own == owner:
            continue
        a1, b1 = x1 - ox, y1 - oy
        a2, b2 = x2 - ox, y2 - oy
        t1 = a1 * dx + b1 * dy; p1 = a1 * (-dy) + b1 * dx
        t2 = a2 * dx + b2 * dy; p2 = a2 * (-dy) + b2 * dx
        ang = math.atan2(p2 - p1, t2 - t1)
        aa = abs(ang)
        if aa < par or abs(aa - math.pi) < par:
            plo, phi = rlo, rhi
        else:
            plo, phi = slo, shi
        if p1 > p2:
            t1, t2, p1, p2 = t2, t1, p2, p1
        if p2 <= plo or p1 >= phi:
            continue
        if p2 - p1 < 1e-9:
            ta, tb = (t1, t2) if t1 < t2 else (t2, t1)
        else:
            k = (t2 - t1) / (p2 - p1)
            ta = t1 + k * (max(plo, p1) - p1)
            tb = t1 + k * (min(phi, p2) - p1)
            if ta > tb:
                ta, tb = tb, ta
        if tb <= after:
            continue                       # 完全落在原中文足迹内 → 既成事实，跳过
        hit = ta if ta > after else after
        if hit < best:
            best = hit
    if best > 1e8:
        return 1e9
    return max(0.0, best - LEAD_K * size)


def page_extent(page, d):
    dx, dy = d
    return max(dx * px + dy * py
               for px in (0.0, page.rect.width) for py in (0.0, page.rect.height))


def compute_avail(page, spans):
    groups = {}
    for i, s in enumerate(spans):
        groups.setdefault((s["dir"], s["perp"]), []).append(i)
    avail = {}
    for key, idxs in groups.items():
        idxs.sort(key=lambda i: spans[i]["t"])
        d = key[0]
        pe = page_extent(page, d)
        for k, i in enumerate(idxs):
            end = spans[idxs[k + 1]]["t"] - GAP if k + 1 < len(idxs) else pe
            avail[i] = max(0.0, min(end, pe) - spans[i]["t"])
    return avail


def fit_size(text, allow, orig, floor=SHRINK_FLOOR):
    per_pt = FONT.text_length(text, fontsize=1.0)
    if per_pt <= 0:
        return orig
    s = min(orig, allow / per_pt if allow > 0 else orig)
    return max(s, max(ABS_MIN_SIZE, floor * orig))


def fit_metrics(text, allow, orig):
    """返回 (k, size)：k = 水平压缩系数（字高不变），size = 字号。
    k*size 之积恰好等于 allow 所需宽度；优先保字号(高度)，不足时先水平压缩。
    """
    W = FONT.text_length(text, fontsize=orig)
    if W <= 0 or allow <= 0:
        return 1.0, orig
    req = allow / W                       # 需要的总宽度比
    if req >= 1.0:
        return 1.0, orig                  # 原尺寸即放得下
    if req >= COND_START:                 # 略紧：轻微缩放即可，不必压缩字形
        return 1.0, orig * req
    r = min(1.0, req / K_MIN)             # 先把压缩用到下限
    r = max(r, SHRINK_FLOOR)              # 再压字号，但不破字号下限
    k = req / r
    if k < K_ABS_MIN:                     # 压缩也不能无限
        k = K_ABS_MIN
        r = min(1.0, req / k)
        r = max(r, SHRINK_FLOOR)
        k = min(1.0, req / r)
    size = orig * r
    if size < ABS_MIN_SIZE:
        size = ABS_MIN_SIZE
        W2 = FONT.text_length(text, fontsize=size)
        k = min(1.0, allow / W2) if W2 > 0 else 1.0
    return max(1e-3, k), size


def choose_name(raw, en_full, allow, orig, prefer=NAME_PREFER):
    """优先完整名；若完整名保不住 prefer 的字高，且短名能明显改善，则用短名。"""
    _, size_full = fit_metrics(en_full, allow, orig)
    if size_full >= prefer * orig - 1e-9:
        return en_full, False
    alt = SHORT.get(raw)
    if alt:
        _, size_alt = fit_metrics(alt, allow, orig)
        if size_alt > size_full + 0.10:   # 至少多保住 0.1pt 高度才值得换名
            return alt, True
    return en_full, False


# ------------------------------------------------------------------ 擦除/写入
def char_quads(span, k=QUAD_K):
    dx, dy = span["dir"]
    ax, ay = dy, -dx
    h = k * span["size"]
    out = []
    for ch in span["chars"]:
        x0, y0, x1, y1 = ch["bbox"]
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        pts = [fitz.Point(cx + sd * h * dx + sa * h * ax,
                          cy + sd * h * dy + sa * h * ay)
               for sd, sa in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
        out.append(fitz.Quad(pts[0], pts[1], pts[2], pts[3]))
    return out


def erase(page, list_of_spans, k=QUAD_K):
    n = 0
    for s in list_of_spans:
        for q in char_quads(s, k):
            page.add_redact_annot(q, fill=None)
            n += 1
    if n:
        page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,
                              graphics=fitz.PDF_REDACT_LINE_ART_NONE,
                              text=fitz.PDF_REDACT_TEXT_REMOVE)


def write_span(page, span, text, size, k=1.0):
    c = span["color"]
    col = ((c >> 16) & 255) / 255, ((c >> 8) & 255) / 255, (c & 255) / 255
    dx, dy = span["dir"]
    # k 只作用于书写方向（水平压缩），字高保持不变
    mat = fitz.Matrix(k * dx, -k * dy, dy, dx, 0, 0)
    tw = fitz.TextWriter(page.rect, color=col)
    tw.append(fitz.Point(*span["origin"]), text, font=FONT, fontsize=size)
    tw.write_text(page, morph=(fitz.Point(*span["origin"]), mat))


def char_index(page):
    idx = set()
    for b in page.get_text("rawdict").get("blocks", []):
        if b.get("type") != 0:
            continue
        for l in b.get("lines", []):
            for s in l.get("spans", []):
                for c in s.get("chars") or []:
                    x0, y0, _, _ = c["bbox"]
                    idx.add((c["c"], int(round(x0)), int(round(y0))))
    return idx


def span_present(span, idx, tol=1):
    for c in span["chars"]:
        x0, y0, _, _ = c["bbox"]
        hx, hy = int(round(x0)), int(round(y0))
        hit = False
        for dx in range(-tol, tol + 1):
            for dy in range(-tol, tol + 1):
                if (c["c"], hx + dx, hy + dy) in idx:
                    hit = True
                    break
            if hit:
                break
        if not hit:
            return False
    return True


def char_present(c, idx, tol=1):
    x0, y0, _, _ = c["bbox"]
    hx, hy = int(round(x0)), int(round(y0))
    for dx in range(-tol, tol + 1):
        for dy in range(-tol, tol + 1):
            if (c["c"], hx + dx, hy + dy) in idx:
                return True
    return False


def write_chars(page, span, chars):
    """按原字符原点逐字回填（只补缺失字符，避免与残留片段叠字）。
    注意：morph 的支点必须是**该字符自己的原点**，否则旋转会把字符甩到别处。"""
    if not chars:
        return
    c0 = span["color"]
    col = ((c0 >> 16) & 255) / 255, ((c0 >> 8) & 255) / 255, (c0 & 255) / 255
    dx, dy = span["dir"]
    mat = fitz.Matrix(dx, -dy, dy, dx, 0, 0)
    for c in chars:
        p = c["origin"]
        tw = fitz.TextWriter(page.rect, color=col)
        tw.append(fitz.Point(p[0], p[1]), c["c"], font=FONT, fontsize=span["size"])
        tw.write_text(page, morph=(fitz.Point(p[0], p[1]), mat))


def restore_missing(page, span, idx):
    """回填一段被连带擦掉部分字符的原文（仅补缺失部分）。
    若缺失部分正好是"尾部连续段"，就把这段作为**一整串**写在残留前缀末端 ——
    逐字按原原点写会因 Helvetica 与 SimSun 字宽不同而在接缝处相撞。
    返回 (写了多少字符, 是否尾部整串)。"""
    chars = span["chars"]
    pres = [char_present(c, idx) for c in chars]
    miss = [i for i, p in enumerate(pres) if not p]
    if not miss:
        return 0, False
    first = miss[0]
    ox, oy = span["origin"]
    dx, dy = span["dir"]
    size = span["size"]
    tail_run = all(pres[:first]) and not any(pres[first:])
    if tail_run:
        if first > 0:
            x0, y0, x1, y1 = chars[first - 1]["bbox"]
            t = max((px - ox) * dx + (py - oy) * dy
                    for px, py in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)))
            start = (ox + t * dx, oy + t * dy)
        else:
            start = (ox, oy)
        text = "".join(c["c"] for c in chars[first:])
        c0 = span["color"]
        col = ((c0 >> 16) & 255) / 255, ((c0 >> 8) & 255) / 255, (c0 & 255) / 255
        tw = fitz.TextWriter(page.rect, color=col)
        tw.append(fitz.Point(start[0], start[1]), text, font=FONT, fontsize=size)
        tw.write_text(page, morph=(fitz.Point(start[0], start[1]),
                                  fitz.Matrix(dx, -dy, dy, dx, 0, 0)))
        return len(miss), True
    write_chars(page, span, [chars[i] for i in miss])
    return len(miss), False


def span_band(span, is_en=False):
    """某段文字的垂向墨迹带与沿向长度（用于文字互压判定）"""
    L = span["ext"] if "ext" in span else span_extent(span)
    if is_en:
        return (INK_BAND[0] * span["size"], INK_BAND[1] * span["size"]), L
    return (-0.90 * span["size"], 0.15 * span["size"]), L


def rect_in_frame(o, ox, oy, dx, dy):
    """把一段文字的墨迹矩形四角投影到 (ox,oy,dir) 局部坐标，返回 (t0,t1,p0,p1)"""
    b, L = span_band(o, is_en=bool(o.get("en")))
    o0x, o0y = o["origin"]
    odx, ody = o["dir"]
    nx, ny = -dy, dx
    ts, ps = [], []
    for t in (0.0, L):
        for p in b:
            X = o0x + t * odx + p * (-ody)
            Y = o0y + t * ody + p * odx
            u, v = X - ox, Y - oy
            ts.append(u * dx + v * dy)
            ps.append(u * nx + v * ny)
    return min(ts), max(ts), min(ps), max(ps)


def find_clear(ox0, oy0, dx, dy, size0, en, k, orig, index, others, owner):
    """为一段英文找一个既不压文字、也不压线的落位。
    先在不缩字号的前提下做垂直微移；仍不行则「适度缩字号 + 微移」兜底。
    返回 (ox, oy, size, L, scale, dlt)；找不到则 None。"""
    nx, ny = -dy, dx
    offsets = [0.0] + [sd * m for m in (0.03, 0.06, 0.09, 0.12, 0.15, 0.18,
                                        0.21, 0.24, 0.27, 0.30, 0.33, 0.36,
                                        0.42, 0.48, 0.54, 0.60)
                       for sd in (-1, 1)]
    floor = max(ABS_MIN_SIZE, SHRINK_FLOOR * orig)
    for sc in (1.0, 0.94, 0.88, 0.82, 0.76, 0.70):
        size = size0 * sc
        if size < floor - 1e-9:
            break
        L = FONT.text_length(en, fontsize=size) * k
        for dlt in offsets:
            cx = ox0 + dlt * size * nx
            cy = oy0 + dlt * size * ny
            if text_conflict(cx, cy, dx, dy, size, L, others, margin=0.10):
                continue
            d0 = avail_len(index, cx, cy, dx, dy, size, 0.0, L + 30.0, owner)
            if d0 < L - LEAD_K * size - 0.15:
                continue
            return cx, cy, size, L, sc, dlt
    return None


def text_conflict(ox, oy, dx, dy, size, L, others, margin=0.35):
    """本段墨迹带是否与 other 文字墨迹矩形相交"""
    p_lo = INK_BAND[0] * size - margin
    p_hi = INK_BAND[1] * size + margin
    for o in others:
        t0, t1, q0, q1 = rect_in_frame(o, ox, oy, dx, dy)
        if t1 <= 0.25 or t0 >= L - 0.25:
            continue
        if q1 <= p_lo or q0 >= p_hi:
            continue
        return True
    return False


# ------------------------------------------------------------------ 单页
def translate_page(page, report, pno):
    spans = collect(page)
    avail = compute_avail(page, spans)

    index = SegIndex()
    index.add_many(drawing_segments(page))
    # 所有其他文本都登记为障碍（墨迹带），防止英文横穿相邻行的位号
    for i, s in enumerate(spans):
        ext = span_extent(s)
        if ext <= 0:
            continue
        index.add_many(rect_edges(s["origin"][0], s["origin"][1],
                                  s["dir"][0], s["dir"][1], 0.0, ext,
                                  INK_BAND[0] * s["size"], INK_BAND[1] * s["size"]),
                       owner=i)

    todo = []
    target_idx = set()
    for i, s in enumerate(spans):
        raw = s["text"]
        if HAN.search(raw):
            en = DICT.get(raw)
            if en is None:
                report["missing"].add(raw)
                continue
        elif FULLPUNCT.search(raw):
            en = normalize_punct(raw)
            if en == raw:
                continue
        else:
            continue
        en = en.strip() or " "
        ext = span_extent(s)
        # 「既成事实」基线要用**实际墨迹长度**，不能用字符 bbox 延伸：
        # 中日韩字形 bbox 比字宽宽约 17%，会把紧邻的符号误判成"原中文已压住"而跳过。
        ink_ext = min(ext, cjk_len(raw, s["size"]))
        a_line = avail.get(i, 0.0)
        cap = LEN_CAP * cjk_len(raw, s["size"])
        maxlen = max(a_line, cap) + 24.0
        corr = avail_len(index, s["origin"][0], s["origin"][1],
                         s["dir"][0], s["dir"][1], s["size"], ink_ext, maxlen, i)
        a = max(0.0, min(a_line, corr, cap))
        todo.append((i, s, raw, en, a, corr, ext, maxlen, ink_ext))
        target_idx.add(i)

    if not todo:
        return 0

    targets = [spans[i] for i in target_idx]
    keep_idx = [i for i in range(len(spans)) if i not in target_idx]

    # 阶段 1：定向四边形擦除（全页仅此一次 apply_redactions）
    erase(page, targets)

    # 阶段 2：差分回填 —— 只补"丢失的字符"，绝不整串重写
    # （整串重写会与擦除后残留的前缀叠加，形成肉眼可见的实心叠字：
    #   实测 GSE6 + GSE6-P1211、E2B-M12LS + E2B-M12LS04-WZ-B1 重叠达 6.75pt）
    idx = char_index(page)
    for i in keep_idx:
        s = spans[i]
        if span_present(s, idx):
            continue
        missing = [c for c in s["chars"] if not char_present(c, idx)]
        if not missing:
            continue
        if len(missing) == len(s["chars"]):
            write_span(page, s, s["nf"], s["size"])       # 整串都没了 → 整串回填
            L = FONT.text_length(s["nf"], fontsize=s["size"])
            tailrun = False
        else:
            n, tailrun = restore_missing(page, s, idx)    # 只补缺失部分
            L = span_extent(s)
        index.add_many(rect_edges(s["origin"][0], s["origin"][1],
                                  s["dir"][0], s["dir"][1], 0.0, L,
                                  INK_BAND[0] * s["size"], INK_BAND[1] * s["size"]))
        report["restored"].append({"page": pno, "text": s["nf"],
                                   "size": round(s["size"], 2),
                                   "partial": len(missing) < len(s["chars"]),
                                   "tailrun": tailrun,
                                   "origin": [round(v, 1) for v in s["origin"]]})

    # 阶段 3：写英文（每条写完即登记为障碍，防止英文互相压字）
    written = []          # 已写英文，供垂直避让时判互压
    nudge = 0
    for i, s, raw, en_full, a, corr, ext, maxlen, ink_ext in todo:
        corr2 = avail_len(index, s["origin"][0], s["origin"][1],
                          s["dir"][0], s["dir"][1], s["size"], ink_ext, maxlen, i)
        a_fin = max(0.0, min(a, corr2))
        # 空间可能因回填位号/已写英文而变小，此处再判一次短名回退
        en, used_short = choose_name(raw, en_full, a_fin, s["size"])
        k, size = fit_metrics(en, a_fin, s["size"])
        L = FONT.text_length(en, fontsize=size) * k      # 实际墨迹宽度（含压缩）

        # ---- 落位：先试原基线，再垂直微移；必要时「缩字号+微移」兜底，
        #      确保英文不压任何文字（含回转位号、邻行标签）
        ox0, oy0 = s["origin"]
        dx, dy = s["dir"]
        others = [spans[j] for j in range(len(spans)) if j != i] + written
        got = find_clear(ox0, oy0, dx, dy, size, en, k, s["size"],
                         index, others, i)
        if got:
            ox, oy, size, L, sc, shift = got
        else:
            ox, oy, sc, shift = ox0, oy0, 1.0, 0.0
        if shift or sc < 0.999:
            nudge += 1
        s2 = dict(s)
        s2["origin"] = (ox, oy)
        write_span(page, s2, en, size, k)
        written.append({"origin": (ox, oy), "dir": s["dir"], "size": size,
                        "ext": L, "text": en, "en": True})
        index.add_many(rect_edges(ox, oy, s["dir"][0], s["dir"][1], 0.0, L,
                                  INK_BAND[0] * size, INK_BAND[1] * size))
        report["rows"].append({
            "page": pno, "zh": s["text"], "en": en,
            "orig_size": round(s["size"], 2), "new_size": round(size, 2),
            "shrink": round(size / s["size"], 3), "k": round(k, 3),
            "allow": round(a_fin, 1), "need": round(L, 1),
            "over": round(L - a_fin, 2), "short": used_short,
            "shift": round(shift, 3),
            "corridor": round(corr, 1), "ext": round(ext, 1),
            "dir": list(s["dir"]), "bbox": [round(v, 1) for v in s["bbox"]],
        })
    report.setdefault("nudged", 0)
    report["nudged"] += nudge
    return len(todo)


def run(src, dst, pages=None, report_path=None):
    doc = fitz.open(src)
    report = {"rows": [], "missing": set(), "restored": []}
    total = 0
    for pno in range(doc.page_count):
        if pages and (pno + 1) not in pages:
            continue
        try:
            total += translate_page(doc[pno], report, pno + 1)
        except Exception as e:
            print(f"   !! 第 {pno+1} 页异常: {type(e).__name__}: {e}")
    doc.save(dst, garbage=3, deflate=True)
    report["missing"] = sorted(report["missing"])
    if report_path:
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=1)
    rows = report["rows"]
    bad = [r for r in rows if r["over"] > 0.1]
    tight = [r for r in rows if r["shrink"] <= SHRINK_FLOOR + 1e-6]
    nshort = len([r for r in rows if r.get("short")])
    ncond = len([r for r in rows if r.get("k", 1.0) < 0.999])
    nshift = len([r for r in rows if abs(r.get("shift", 0.0)) > 1e-6])
    npart = len([r for r in report["restored"] if r.get("partial")])
    print(f"{os.path.basename(src)} -> {os.path.basename(dst)}  替换={total}  "
          f"未收录={len(report['missing'])}  回填位号={len(report['restored'])}(部分{npart})  "
          f"用短名={nshort}  水平压缩={ncond}  垂直微移={nshift}  "
          f"超框={len(bad)}  触下限={len(tight)}")
    for m in report["missing"]:
        print("   MISSING:", repr(m))
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--pages", default="")
    ap.add_argument("--report", default="")
    a = ap.parse_args()
    pgs = [int(x) for x in a.pages.split(",") if x] or None
    run(a.src, a.dst, pgs, a.report or None)
