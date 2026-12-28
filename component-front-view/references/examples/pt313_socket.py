# -*- coding: utf-8 -*-
"""Marc Lichte PT-313 UK (BS1363) modular DIN socket front view, mono symbol style.
Dims from reference screenshot 2 (same housing family): H=78, face block=45, rear body=36, depth=44; W=45."""
import os, sys, math
sys.path.insert(0, r"C:/Users/20504/.workbuddy/skills/component-front-view/scripts")
import fvlib as L

TMP = r"C:/Users/20504/AppData/Local/Temp/q4/out/PT-313"
os.makedirs(TMP, exist_ok=True)
K = "#111111"

def T(s, x, y, fs, anchor="start", width=None, font="SERIF", layer="SILK", weight=400):
    return L.text(s, x, y, fs, fill=K, weight=weight, anchor=anchor, font=font, width=width, layer=layer)

def R(x, y, w, h, sw=0.3, rx=0, layer="BODY"):
    return L.rect(x, y, w, h, stroke=K, sw=sw, rx=rx, layer=layer)

def LN(x1, y1, x2, y2, sw=0.26, layer="DETAIL"):
    return L.line(x1, y1, x2, y2, stroke=K, sw=sw, layer=layer)

def C(cx, cy, r, sw=0.28, layer="DETAIL"):
    return L.circle(cx, cy, r, stroke=K, sw=sw, layer=layer)

def scr(cx, cy, r, swc=0.55, layer="SCREW"):
    return [C(cx, cy, r, sw=0.3, layer=layer),
            LN(cx - r * 0.62, cy, cx + r * 0.62, cy, sw=swc, layer=layer),
            LN(cx, cy - r * 0.62, cx, cy + r * 0.62, sw=swc, layer=layer)]

def hatch_rect(x, y, w, h, step=1.3, sw=0.2, layer="SHUTTER"):
    """45-degree diagonal hatch lines clipped to rect (line: x+y=C)."""
    out = []
    c0 = x + y + step * 0.5
    c1 = x + w + y + h
    Cv = c0
    while Cv < c1:
        xa = max(x, Cv - (y + h)); xb = min(x + w, Cv - y)
        if xb - xa > 0.25:
            out.append(L.poly([(xa, Cv - xa), (xb, Cv - xb)], stroke=K, sw=sw, close=False, layer=layer))
        Cv += step
    return out

def round_corner(cx, cy, r, a0, a1, n=6):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def pt313():
    W, H = 45.0, 78.0
    p = []
    # face block 45 x 45 (y 16.5 .. 61.5)
    p.append(R(0, 16.5, 45.0, 45.0, sw=0.5, rx=1.2, layer="OUTLINE"))
    # top step: x 0.75..44.25, y 0..16.5, top corners r2.0
    pts = [(0.75, 16.5), (0.75, 2.0)]
    pts += round_corner(2.75, 2.0, 2.0, 180, 270)
    pts += round_corner(42.25, 2.0, 2.0, 270, 360)
    pts += [(44.25, 16.5)]
    p.append(L.poly(pts, stroke=K, sw=0.5, close=True, layer="OUTLINE"))
    # bottom step: x 0.75..44.25, y 61.5..78, bottom corners r2.0
    pts = [(0.75, 61.5), (44.25, 61.5), (44.25, 76.0)]
    pts += round_corner(42.25, 76.0, 2.0, 0, 90)
    pts += round_corner(2.75, 76.0, 2.0, 90, 180)
    pts += [(0.75, 61.5)]
    p.append(L.poly(pts, stroke=K, sw=0.5, close=True, layer="OUTLINE"))
    # step lips (bevel shadow lines)
    p.append(LN(0.75, 15.3, 44.25, 15.3, sw=0.22))
    p.append(LN(0.75, 62.7, 44.25, 62.7, sw=0.22))
    # recessed face bezel
    p.append(R(2.0, 18.5, 41.0, 41.0, sw=0.32, rx=3.2, layer="BEZEL"))
    # ---- top step: earth symbol + screw
    ex, ey = 11.6, 7.3
    p.append(C(ex, ey, 2.6, sw=0.28, layer="SYMBOL"))
    p.append(LN(ex, ey - 1.55, ex, ey + 0.25, sw=0.26, layer="SYMBOL"))
    p.append(LN(ex - 1.05, ey + 0.25, ex + 1.05, ey + 0.25, sw=0.26, layer="SYMBOL"))
    p.append(LN(ex - 0.68, ey + 0.75, ex + 0.68, ey + 0.75, sw=0.26, layer="SYMBOL"))
    p.append(LN(ex - 0.32, ey + 1.25, ex + 0.32, ey + 1.25, sw=0.26, layer="SYMBOL"))
    p.append(C(22.5, 6.6, 3.6, sw=0.35, layer="SCREW"))
    p += scr(22.5, 6.6, 2.95, swc=0.55)
    # ---- face markings
    p.append(T("PT-313", 6.6, 26.2, 3.1, width=8.2))
    p.append(T("13A", 11.2, 30.4, 2.9, anchor="middle", width=4.6))
    p.append(T("250V~", 6.6, 33.7, 2.8, width=8.2))
    # CE mark
    p.append(T("CE", 22.5, 44.0, 5.0, anchor="middle", weight=700, width=6.0))
    # earth aperture window 4.6 x 8.7 centered (22.5, 29.0)
    p.append(R(19.7, 24.2, 5.6, 9.7, sw=0.3, rx=0.4, layer="WINDOW"))
    p.append(R(20.2, 24.7, 4.6, 8.7, sw=0.3, rx=0.2, layer="WINDOW"))
    p.append(LN(20.2, 29.4, 24.8, 29.4, sw=0.26, layer="WINDOW"))
    p += hatch_rect(20.2, 24.7, 4.6, 4.7, step=1.35, sw=0.2)
    # lower L / N aperture windows 7.0 x 4.2 centered x = 11.3 / 33.7, y 49.4..53.6
    for cx in (11.3, 33.7):
        p.append(R(cx - 4.0, 48.9, 8.0, 5.2, sw=0.3, rx=0.4, layer="WINDOW"))
        p.append(R(cx - 3.5, 49.4, 7.0, 4.2, sw=0.3, rx=0.15, layer="WINDOW"))
        p += hatch_rect(cx - 3.5, 49.4, 7.0, 4.2, step=1.45, sw=0.2)
    # brand on face
    p.append(T("Marc Lichte", 22.4, 55.0, 2.9, anchor="middle", weight=700, width=11.4))
    # ---- bottom step: N / L letters + screws + recesses
    p.append(T("N", 4.9, 71.2, 4.0, anchor="middle", width=3.1))
    p.append(T("L", 40.1, 71.2, 4.0, anchor="middle", width=2.7))
    for cx in (13.75, 31.25):
        p.append(C(cx, 67.5, 3.6, sw=0.35, layer="SCREW"))
        p += scr(cx, 67.5, 2.95, swc=0.55)
    return p

meta = dict(
    model="PT-313", W=45.0, H=78.0, w_label="45", h_label="78",
    chain=([0, 7.8, 14.8, 30.2, 37.2, 45], ["7.8", "7.0", "15.4", "7.0", "7.8"]),
    notes=[
        "Marc Lichte PT-313 英标 13A 250V~ 模数化导轨插座（BS 1363 三孔）。",
        "图2 参考尺寸：78=总高，45=面块（45×45 方块），36=后体高，44=总深 mm。",
        "正面高度分配 16.5 + 45 + 16.5 = 78；上/下台阶宽 43.5（居中）。",
        "端子：上方 E（接地，带接地符号）；下方左 N、右 L，均为十字槽螺钉。",
        "面板：PT-313 / 13A / 250V~ / CE / Marc Lichte；三孔带绿色安全门（斜线填充）。",
        "上孔竖 4.6×8.7；下两孔横 7.0×4.2，孔心距 22.4；孔位与丝印按产品图测绘。",
        "后体高 36 居中位于面块之后、总深 44；宽度取面块 45。",
    ],
    tb_rows=[
        ("型号", "PT-313", 3.2, 700, "LATIN_B"),
        ("名称 / 品牌", "Marc Lichte 英标 13A 模数化导轨插座（BS 1363）", 2.05, 500, "CJK"),
        ("视图 / 比例", "正视图（黑白符号）  1:1", 2.2, 500, "CJK"),
        ("外形尺寸 宽×高×深", "45 × 78 × 44 mm（后体高 36）", 2.3, 600, "CJK"),
        ("数据来源", "图2 同壳参考尺寸（78/45/36/44）+ 图1 产品图测绘；2026-12-21", 1.85, 400, "CJK"),
    ],
)

prims = pt313()
r = L.build_sheet(prims, meta, TMP + "/PT-313.svg", TMP + "/PT-313.dxf", mono=True)
for ln in meta["notes"]:
    nw = L.natural_width(ln, "CJK", 2.15 * 0.72)
    print("note width %.1f %s" % (nw, ln[:20]))
print(r)
