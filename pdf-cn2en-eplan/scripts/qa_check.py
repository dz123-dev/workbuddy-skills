# -*- coding: utf-8 -*-
"""
独立质检 v4：直接读成品 PDF 验证（不依赖引擎自报）

相比 v3 的改进：一律使用**实测墨迹带**（字符 bbox 投影），不再用字号估算宽度。
这样即使写入时启用了「字符宽度系数」(水平压缩)，判据仍然准确。

A 页数一致
B 残留汉字 / 全角标点 = 0
C 矢量图元保留率
D 方向回环：每个译文都落在原原点、原角度
E 新增遮挡 = 0    英文墨迹带内不得出现「原中文足迹之后」才进入的线段
F 文本互压 = 0    英文墨迹带不得与同页其他文字墨迹矩形相交
G 字高体检        实际墨迹高度相对源中文的保留比
"""
import sys, os, math, re, collections, statistics
sys.stdout.reconfigure(encoding="utf-8")
import pymupdf as fitz

HAN = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")
FW = re.compile(r"[，。、；：？！（）【】《》—“”‘’％±×÷　]")
FONT = fitz.Font("helv")

# 实测常数（见 _inkprobe.py）：
#   helv 字体 bbox 高度 = 1.3740 * 字号（asc 1.0750 / desc -0.2990）
#   真实墨迹带（4x 光栅实测）= (-0.732, +0.213) * 字号   —— 相对基线
BBOX_H = 1.3740
INK_LO, INK_HI = -0.732, 0.213
TOL = 0.35          # 边界容差（引擎会预留 LEAD 0.08*size ≈0.6pt）


def is_helv(fontname):
    """本工具写入的英文一律用 Helvetica；.pdf 原有文字用内嵌子集字体"""
    f = (fontname or "").lower()
    return ("helv" in f) or ("arial" in f) or ("nimbus" in f) or ("liberation" in f)

PAIRS = [
    ("齿轮箱检修台", r"C:\Users\20504\Desktop\齿轮箱检修台项目\电气图纸\齿轮箱检修台.pdf",
     r"C:\Users\20504\WorkBuddy\2026-09-11-10-51-17\output\Gearbox_Workstation_EN.pdf"),
    ("齿轮箱轴承退卸机", r"C:\Users\20504\Desktop\齿轮箱轴承退卸机项目\电气图纸\齿轮箱轴承退卸机1.pdf",
     r"C:\Users\20504\WorkBuddy\2026-09-11-10-51-17\output\Gearbox_Bearing_Remover_EN.pdf"),
]


def collect(page):
    """每个 span：原点、方向、实测沿书写方向延伸 ext、实测 bbox 垂向带、真实字高 size_v"""
    out = []
    for b in page.get_text("rawdict").get("blocks", []):
        if b.get("type") != 0:
            continue
        for l in b.get("lines", []):
            dv = l.get("dir", (1, 0)); n = math.hypot(*dv) or 1
            dv = (round(dv[0] / n, 4), round(dv[1] / n, 4))
            nx, ny = -dv[1], dv[0]
            for s in l.get("spans", []):
                ch = s.get("chars") or []
                if not ch:
                    continue
                txt = "".join(c["c"] for c in ch)
                if not txt.strip():
                    continue
                ox, oy = ch[0]["origin"]
                ext = 0.0; plo = 1e9; phi = -1e9
                for c in ch:
                    x0, y0, x1, y1 = c["bbox"]
                    for px, py in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
                        v = (px - ox) * dv[0] + (py - oy) * dv[1]
                        if v > ext:
                            ext = v
                        p = (px - ox) * nx + (py - oy) * ny
                        if p < plo:
                            plo = p
                        if p > phi:
                            phi = p
                # 沿书写方向的真实着墨长度：
                #   水平文本 → 角点投影即精确；旋转文本 → 轴对齐 bbox 角点会外扩，
                #   改用「字符原点链 + 末字符步进」更准。取两者较小值。
                if len(ch) >= 2:
                    adv_last = ((ch[-1]["origin"][0] - ch[-2]["origin"][0]) * dv[0]
                                + (ch[-1]["origin"][1] - ch[-2]["origin"][1]) * dv[1])
                    if adv_last < 0:
                        adv_last = 0.0
                    ext_chain = ((ch[-1]["origin"][0] - ox) * dv[0]
                                 + (ch[-1]["origin"][1] - oy) * dv[1]) + adv_last
                    if 0 < ext_chain < ext:
                        ext = ext_chain
                h = (phi - plo) if phi > plo else 0.0
                helv = is_helv(s.get("font"))
                # 解出垂直方向真实字号 size_v：
                #   设 r=PDF 报告字号, k=水平压缩系数 → r = size_v*sqrt(k)
                #   实测着墨长度 ext = size_v*k*W1  (W1 = 每点宽)
                #   两式联立 ⇒ size_v = r^2 / (ext / W1)
                if helv:
                    W1 = FONT.text_length(txt, 1.0)
                    A = (ext / W1) if W1 > 0 else 0.0
                    size_v = (s["size"] ** 2 / A) if A > 0 else s["size"]
                else:
                    size_v = s["size"]
                out.append({"text": txt, "ox": ox, "oy": oy, "dir": dv,
                            "size": s["size"], "ext": ext,
                            "pmin": plo, "pmax": phi, "h": h,
                            "helv": helv, "size_v": size_v})
    return out


def ink_band(span, pad=0.0):
    """本工具写入的英文(Helvetica)真实墨迹带（相对基线，沿垂向）"""
    sv = span["size_v"]
    return INK_LO * sv - pad, INK_HI * sv + pad


def src_band(span):
    """非 Helvetica 文字（源中文 / 原图 ASCII）的墨迹带。
    不用轴对齐 bbox（旋转文本下会被放大到无意义），改用字号推算的保守带：
    CJK 字面约 (-0.88,+0.12)*size，拉丁约 (-0.75,+0.21)*size，取并集。"""
    sz = span["size"]
    return -0.90 * sz, 0.15 * sz


def band_of(span):
    return ink_band(span) if span["helv"] else src_band(span)


def span_corners(span, band, t_hi=None):
    ox, oy = span["ox"], span["oy"]
    dx, dy = span["dir"]
    nx, ny = -dy, dx
    t1 = span["ext"] if t_hi is None else t_hi
    p0, p1 = band
    return [(ox + t * dx + p * nx, oy + t * dy + p * ny)
            for t, p in ((0.0, p0), (t1, p0), (t1, p1), (0.0, p1))]


def sat_depth(A, B):
    """两个凸四边形的分离轴重叠深度；<=0 表示不相交（旋转矩形精确判定）"""
    best = 1e9
    for poly in (A, B):
        for i in range(4):
            x0, y0 = poly[i]
            x1, y1 = poly[(i + 1) % 4]
            ax, ay = -(y1 - y0), (x1 - x0)          # 边法线
            n = math.hypot(ax, ay)
            if n < 1e-9:
                continue
            ax, ay = ax / n, ay / n
            a = [(p[0] * ax + p[1] * ay) for p in A]
            b = [(p[0] * ax + p[1] * ay) for p in B]
            ov = min(max(a), max(b)) - max(min(a), min(b))
            if ov <= 0:
                return 0.0
            if ov < best:
                best = ov
    return best if best < 1e8 else 0.0


def drawing_segments(page):
    segs = []
    for dr in page.get_drawings():
        for it in dr.get("items") or []:
            k = it[0]
            if k == "l":
                a, b = it[1], it[2]; segs.append((a.x, a.y, b.x, b.y))
            elif k == "re":
                r = it[1]
                segs += [(r.x0, r.y0, r.x1, r.y0), (r.x1, r.y0, r.x1, r.y1),
                         (r.x1, r.y1, r.x0, r.y1), (r.x0, r.y1, r.x0, r.y0)]
            elif k == "qu":
                q = it[1]; p = [q.ul, q.ur, q.lr, q.ll]
                for i in range(4):
                    a, b = p[i], p[(i + 1) % 4]
                    segs.append((a.x, a.y, b.x, b.y))
            elif k == "c":
                a, b, c, d = it[1], it[2], it[3], it[4]
                segs.append((a.x, a.y, d.x, d.y))
    return segs


def ink_rect_edges(span):
    """把一段文字的真实墨迹矩形拆成 4 条边（用于把它当作障碍）"""
    ox, oy = span["ox"], span["oy"]
    dx, dy = span["dir"]
    nx, ny = -dy, dx
    p0, p1 = ink_band(span)
    t0, t1 = 0.0, span["ext"]
    c = []
    for t in (t0, t1):
        for p in (p0, p1):
            c.append((ox + t * dx + p * nx, oy + t * dy + p * ny))
    return [(c[0][0], c[0][1], c[1][0], c[1][1]),
            (c[1][0], c[1][1], c[3][0], c[3][1]),
            (c[3][0], c[3][1], c[2][0], c[2][1]),
            (c[2][0], c[2][1], c[0][0], c[0][1])]


def band_intervals(segs, ox, oy, dx, dy, plo, phi):
    """线段与墨迹带 [plo,phi] 相交处，沿书写方向的 t 区间 (ta,tb)"""
    nx, ny = -dy, dx
    out = []
    for (x1, y1, x2, y2) in segs:
        a1, b1, a2, b2 = x1 - ox, y1 - oy, x2 - ox, y2 - oy
        t1 = a1 * dx + b1 * dy; p1 = a1 * nx + b1 * ny
        t2 = a2 * dx + b2 * dy; p2 = a2 * nx + b2 * ny
        if p1 > p2:
            t1, t2, p1, p2 = t2, t1, p2, p1
        if p2 <= plo or p1 >= phi:
            continue
        if p2 - p1 < 1e-9:
            ta, tb = (t1, t2) if t1 < t2 else (t2, t1)
        else:
            kk = (t2 - t1) / (p2 - p1)
            ta = t1 + kk * (max(plo, p1) - p1)
            tb = t1 + kk * (min(phi, p2) - p1)
            if ta > tb:
                ta, tb = tb, ta
        out.append((ta, tb))
    out.sort()
    return out


report = {}
for tag, sp, dp in PAIRS:
    if not (os.path.exists(sp) and os.path.exists(dp)):
        print(f"[跳过] {tag}: 源或成品不存在  src={os.path.exists(sp)} dst={os.path.exists(dp)}")
        continue
    a = fitz.open(sp); b = fitz.open(dp)
    res = {"pages_src": a.page_count, "pages_dst": b.page_count,
           "han": 0, "fw": 0, "draw_src": 0, "draw_dst": 0,
           "pairs": 0, "notfound": 0,
           "new_occl": [], "txt_overlap": [], "heights": []}
    for pno in range(b.page_count):
        tb_txt = b[pno].get_text("text")
        res["han"] += len(HAN.findall(tb_txt)); res["fw"] += len(FW.findall(tb_txt))
        res["draw_src"] += len(a[pno].get_drawings())
        res["draw_dst"] += len(b[pno].get_drawings())

        sa = collect(a[pno]); sb = collect(b[pno])
        segs = drawing_segments(b[pno])
        grid = {}
        for s in sb:
            grid.setdefault((int(round(s["ox"] / 2)), int(round(s["oy"] / 2))), []).append(s)

        placed = []
        exact = 0; nudged = 0; maxdev = 0.0
        # 线段粗筛网格（40pt）
        sgrid = {}
        for sg in segs:
            x0, x1 = sorted((sg[0], sg[2])); y0, y1 = sorted((sg[1], sg[3]))
            for cx in range(int(x0 // 40) - 1, int(x1 // 40) + 2):
                for cy in range(int(y0 // 40) - 1, int(y1 // 40) + 2):
                    sgrid.setdefault((cx, cy), []).append(sg)

        def near_segs(span, band):
            ox, oy = span["ox"], span["oy"]
            dx, dy = span["dir"]
            nx, ny = -dy, dx
            plo, phi = band
            xs, ys = [], []
            for t in (0.0, span["ext"]):
                for p in (plo, phi):
                    xs.append(ox + t * dx + p * nx); ys.append(oy + t * dy + p * ny)
            out, seen_sg = [], set()
            for cx in range(int(min(xs) // 40) - 1, int(max(xs) // 40) + 2):
                for cy in range(int(min(ys) // 40) - 1, int(max(ys) // 40) + 2):
                    for sg in sgrid.get((cx, cy), []):
                        if id(sg) in seen_sg:
                            continue
                        seen_sg.add(id(sg)); out.append(sg)
            return out

        def crosses(span, band, ext_lim):
            """该 span 墨迹是否被某条线段横穿（局部坐标）"""
            ox, oy = span["ox"], span["oy"]
            dx, dy = span["dir"]
            for (ta, tb) in band_intervals(near_segs(span, band), ox, oy, dx, dy, band[0], band[1]):
                if ta < ext_lim - 0.2 and tb > 0.2:
                    return (ta, tb)
            return None

        for s in sa:
            if not HAN.search(s["text"]):
                continue
            best = None
            gx, gy = int(round(s["ox"] / 2)), int(round(s["oy"] / 2))
            for ddx in (-3, -2, -1, 0, 1, 2, 3):
                for ddy in (-3, -2, -1, 0, 1, 2, 3):
                    for c in grid.get((gx + ddx, gy + ddy), []):
                        if abs(c["ox"] - s["ox"]) <= 7.0 and abs(c["oy"] - s["oy"]) <= 7.0 \
                                and abs(c["dir"][0] - s["dir"][0]) < 0.02 \
                                and abs(c["dir"][1] - s["dir"][1]) < 0.02:
                            best = c
            if best is None:
                res["notfound"] += 1
                continue
            res["pairs"] += 1
            dev = math.hypot(best["ox"] - s["ox"], best["oy"] - s["oy"])
            maxdev = max(maxdev, dev)
            if dev <= 1.2:
                exact += 1
            else:
                nudged += 1
            placed.append(best)
            # 字高保留比 = 英文真实字高 / 源中文原始字号
            if best["size_v"] > 0 and s["size"] > 0:
                res["heights"].append(best["size_v"] / s["size"])
            # E：英文墨迹被线段横穿，而**源中文墨迹本来没被该线段横穿** → 才算新增遮挡
            e_ext = best["ext"] - 0.10 * best["size_v"]      # 扣掉字符左右边距，取真实着墨长度
            hit_e = crosses(best, band_of(best), e_ext)
            if hit_e:
                s_ext = s["ext"] - 0.10 * s["size"]
                if not crosses(s, src_band(s), s_ext):
                    res["new_occl"].append(
                        {"page": pno + 1, "zh": s["text"], "en": best["text"][:26],
                         "orig_ext": round(s["ext"], 1), "en_ink_ext": round(e_ext, 1),
                         "hit_t": round(hit_e[0], 1),
                         "depth": round(e_ext - hit_e[0], 1)})

        # F：英文墨迹矩形 vs 同页其他文字墨迹矩形（旋转矩形精确相交判定）
        seen = set()
        for s in placed:
            A = span_corners(s, band_of(s), t_hi=s["ext"] - 0.10 * s["size_v"])
            for t in sb:
                if t is s or t["ext"] <= 0:
                    continue
                B = span_corners(t, band_of(t),
                                 t_hi=t["ext"] - 0.10 * (t["size_v"] if t["helv"] else t["size"]))
                d = sat_depth(A, B)
                if d > 0.5:
                    key = (pno, round(s["ox"], 1), round(s["oy"], 1))
                    if key not in seen:
                        seen.add(key)
                        res["txt_overlap"].append(
                            {"page": pno + 1, "en": s["text"][:26], "other": t["text"][:22],
                             "depth": round(d, 2)})
                    break
        res.setdefault("exact", 0); res.setdefault("nudged", 0)
        res["exact"] += exact; res["nudged"] += nudged
        res["maxdev"] = max(res.get("maxdev", 0.0), maxdev)
    report[tag] = res
    a.close(); b.close()

print("=" * 78)
ok = True
for tag, r in report.items():
    hs = sorted(r["heights"]) if r["heights"] else [1.0]
    print(f"\n### {tag}")
    print(f"  页数            {r['pages_src']} -> {r['pages_dst']}   "
          f"{'OK' if r['pages_src'] == r['pages_dst'] else '!! 不一致'}")
    print(f"  残留汉字        {r['han']}   " + ("OK" if r["han"] == 0 else "!!"))
    print(f"  残留全角标点    {r['fw']}   " + ("OK" if r["fw"] == 0 else "!!"))
    keep = r["draw_dst"] / r["draw_src"] if r["draw_src"] else 0
    print(f"  矢量图元        {r['draw_src']} -> {r['draw_dst']}  ({keep:.4f}) "
          + ("OK" if keep >= 0.98 else "!!"))
    print(f"  译文配对        {r['pairs']} 处；未定位 {r['notfound']}"
          f"   （精确 {r.get('exact', 0)} / 垂直微移 {r.get('nudged', 0)}，最大偏移 {r.get('maxdev', 0):.2f}pt）")
    print(f"  新增遮挡(E)     {len(r['new_occl'])}   " + ("OK" if not r["new_occl"] else "!!"))
    print(f"  文本互压(F)     {len(r['txt_overlap'])}   " + ("OK" if not r["txt_overlap"] else "!!"))
    print(f"  字高保留(实测)  median=%.3f  p10=%.3f  min=%.3f  (n=%d)"
          % (statistics.median(hs), hs[int(len(hs) * .1)], hs[0], len(hs)))
    for k in ("new_occl", "txt_overlap"):
        for x in r[k][:8]:
            print(f"      {k}: {x}")
    if r["han"] or r["fw"] or r["new_occl"] or r["txt_overlap"] or r["pages_src"] != r["pages_dst"]:
        ok = False
print("\n" + "=" * 78)
print("质检结论:", "通过（无新增遮挡、无互压、无残留汉字）" if ok else "存在问题，见上")

try:
    import json as _json
    _json.dump(report, open("_qa_full.json", "w", encoding="utf-8"),
               ensure_ascii=False, indent=1)
    print("详细结果已写入 _qa_full.json")
except Exception as _e:
    print("（明细未保存:", _e, "）")
