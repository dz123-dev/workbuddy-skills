# -*- coding: utf-8 -*-
"""全对全文字重叠检测：成品页内任意两段文字的墨迹矩形是否相交（SAT 精确判定）
区分：英文-英文 / 英文-原图文字 / 原图-原图（后者属源图既有）
"""
import sys, os, math, re, collections
sys.stdout.reconfigure(encoding="utf-8")
import pymupdf as fitz

BBOX_H = 1.3740
INK_LO, INK_HI = -0.732, 0.213
HAN = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")


def is_helv(f):
    f = (f or "").lower()
    return ("helv" in f) or ("arial" in f) or ("nimbus" in f) or ("liberation" in f)


def collect(page):
    out = []
    for b in page.get_text("rawdict").get("blocks", []):
        if b.get("type") != 0:
            continue
        for l in b.get("lines", []):
            dv = l.get("dir", (1, 0)); n = math.hypot(*dv) or 1
            dv = (dv[0] / n, dv[1] / n)
            nx, ny = -dv[1], dv[0]
            for s in l.get("spans", []):
                ch = s.get("chars") or []
                if not ch:
                    continue
                txt = "".join(c["c"] for c in ch)
                if not txt.strip():
                    continue
                ox, oy = ch[0]["origin"]
                ext = 0.0
                for c in ch:
                    x0, y0, x1, y1 = c["bbox"]
                    for px, py in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
                        ext = max(ext, (px - ox) * dv[0] + (py - oy) * dv[1])
                if len(ch) >= 2:
                    adv = ((ch[-1]["origin"][0] - ch[-2]["origin"][0]) * dv[0]
                           + (ch[-1]["origin"][1] - ch[-2]["origin"][1]) * dv[1])
                    ch_ext = ((ch[-1]["origin"][0] - ox) * dv[0]
                              + (ch[-1]["origin"][1] - oy) * dv[1]) + max(0.0, adv)
                    if 0 < ch_ext < ext:
                        ext = ch_ext
                helv = is_helv(s.get("font"))
                W1 = fitz.Font("helv").text_length(txt, 1.0)
                if helv and W1 > 0 and ext > 0:
                    size_v = (s["size"] ** 2) / (ext / W1)
                else:
                    size_v = s["size"]
                out.append({"text": txt, "ox": ox, "oy": oy, "dir": dv, "ext": ext,
                            "helv": helv, "size": s["size"], "size_v": size_v,
                            "font": s.get("font", "")})
    return out


def corners(sp):
    ox, oy = sp["ox"], sp["oy"]; dx, dy = sp["dir"]
    nx, ny = -dy, dx
    if sp["helv"]:
        p0, p1 = INK_LO * sp["size_v"], INK_HI * sp["size_v"]
    else:
        p0, p1 = -0.90 * sp["size"], 0.15 * sp["size"]
    t1 = sp["ext"] - (0.10 * sp["size_v"] if sp["helv"] else 0.06 * sp["size"])
    return [(ox + t * dx + p * nx, oy + t * dy + p * ny)
            for t, p in ((0.0, p0), (t1, p0), (t1, p1), (0.0, p1))]


def sat(A, B):
    best = 1e9
    for poly in (A, B):
        for i in range(4):
            x0, y0 = poly[i]; x1, y1 = poly[(i + 1) % 4]
            ax, ay = -(y1 - y0), (x1 - x0)
            n = math.hypot(ax, ay)
            if n < 1e-9:
                continue
            ax, ay = ax / n, ay / n
            a = [p[0] * ax + p[1] * ay for p in A]
            b = [p[0] * ax + p[1] * ay for p in B]
            o = min(max(a), max(b)) - max(min(a), min(b))
            if o <= 0:
                return 0.0
            best = min(best, o)
    return best if best < 1e8 else 0.0


def run(dst, label, min_depth=0.25):
    doc = fitz.open(dst)
    rows = []
    for pno in range(doc.page_count):
        sps = collect(doc[pno])
        cs = [corners(s) for s in sps]
        # 网格粗筛
        grid = {}
        for i, s in enumerate(sps):
            xs = [p[0] for p in cs[i]]; ys = [p[1] for p in cs[i]]
            for cx in range(int(min(xs) // 30), int(max(xs) // 30) + 1):
                for cy in range(int(min(ys) // 30), int(max(ys) // 30) + 1):
                    grid.setdefault((cx, cy), []).append(i)
        seen = set()
        for i, s in enumerate(sps):
            xs = [p[0] for p in cs[i]]; ys = [p[1] for p in cs[i]]
            cand = set()
            for cx in range(int(min(xs) // 30), int(max(xs) // 30) + 1):
                for cy in range(int(min(ys) // 30), int(max(ys) // 30) + 1):
                    cand.update(grid.get((cx, cy), []))
            for j in cand:
                if j <= i:
                    continue
                d = sat(cs[i], cs[j])
                if d > min_depth:
                    key = (pno, i, j)
                    if key in seen:
                        continue
                    seen.add(key)
                    a, b = sps[i], sps[j]
                    kind = ("E-E" if (a["helv"] and b["helv"]) else
                            "E-Orig" if (a["helv"] or b["helv"]) else "Orig-Orig")
                    rows.append({"page": pno + 1, "kind": kind, "depth": round(d, 2),
                                 "en": a["text"][:26] if a["helv"] else a["text"][:20],
                                 "other": b["text"][:26] if b["helv"] else b["text"][:20],
                                 "ox": round(a["ox"], 1), "oy": round(a["oy"], 1),
                                 "ox2": round(b["ox"], 1), "oy2": round(b["oy"], 1),
                                 "size": round(a["size"], 2)})
    print("### %s" % label)
    c = collections.Counter(r["kind"] for r in rows)
    print("  重叠对总数 %d   %s" % (len(rows), dict(c)))
    worst = sorted(rows, key=lambda r: -r["depth"])[:12]
    for r in worst:
        print("    p%-2d %-8s depth=%.2f  %r ↔ %r  @(%.0f,%.0f) size=%.1f"
              % (r["page"], r["kind"], r["depth"], r["en"], r["other"], r["ox"], r["oy"], r["size"]))
    return rows


if __name__ == "__main__":
    dst = sys.argv[1] if len(sys.argv) > 1 else "output/Gearbox_Workstation_EN.pdf"
    rows = run(dst, os.path.basename(dst))
    import json
    out = sys.argv[2] if len(sys.argv) > 2 else "_overlap_report.json"
    json.dump(rows, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("明细 ->", out)
