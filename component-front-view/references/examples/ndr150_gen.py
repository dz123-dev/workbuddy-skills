# -*- coding: utf-8 -*-
"""MEAN WELL NDR-150-24 DIN-rail PSU front view (mono symbol style).
Official dimensions: 40 x 125.2 x 113.5 mm (W x H x D)."""
import os, sys, math
sys.path.insert(0, r"C:/Users/20504/.workbuddy/skills/component-front-view/scripts")
import fvlib as L

TMP = r"C:/Users/20504/AppData/Local/Temp/q5/out/NDR-150-24"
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

def ARC(cx, cy, r, a0, a1, sw=0.25, layer="DETAIL", n=18):
    pts = [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
            cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    return L.poly(pts, stroke=K, sw=sw, close=False, layer=layer)

def scr(cx, cy, r, swc=0.5, layer="SCREW"):
    return [C(cx, cy, r, sw=0.3, layer=layer),
            LN(cx - r * 0.62, cy, cx + r * 0.62, cy, sw=swc, layer=layer),
            LN(cx, cy - r * 0.62, cx, cy + r * 0.62, sw=swc, layer=layer)]

def ndr150():
    W, H = 40.0, 125.2
    p = [R(0, 0, W, H, sw=0.5, rx=1.6, layer="OUTLINE"),
         R(0.8, 0.8, W - 1.6, H - 1.6, sw=0.22, rx=1.2, layer="DETAIL")]
    # top 4-pos terminal block
    p.append(R(6.2, 0.9, 26.9, 12.5, sw=0.38, rx=0.8, layer="TERMINAL"))
    p.append(R(7.2, 1.9, 24.9, 10.5, sw=0.22, rx=0.5, layer="DETAIL"))
    tcx = [6.2 + 26.9 * (i + 0.5) / 4.0 for i in range(4)]
    for cx in tcx:
        p += scr(cx, 7.15, 2.45, swc=0.5)
    for s, cx in zip(("-V", "-V", "+V", "+V"), tcx):
        p.append(T(s, cx, 18.4, 2.5, anchor="middle", width=3.2))
    p.append(T('"Terminal torque 5 Lb-in"', 37.2, 20.9, 1.5, anchor="end", width=16.2))
    # MEAN WELL logo box
    p.append(R(3.8, 28.8, 13.4, 7.6, sw=0.42, rx=0.4, layer="LOGO"))
    p.append(R(4.5, 29.5, 12.0, 3.6, sw=0.22, rx=0.2, layer="LOGO"))
    p.append(T("MW", 10.5, 33.1, 3.7, anchor="middle", weight=700, width=9.2))
    p.append(T("MEAN WELL", 10.5, 36.0, 1.32, anchor="middle", weight=700, width=9.6))
    # +V ADJ pot
    cx, cy = 25.6, 32.6
    p.append(C(cx, cy, 2.5, sw=0.35, layer="POT"))
    p.append(C(cx, cy, 1.75, sw=0.25, layer="POT"))
    p.append(LN(cx - 1.05, cy - 1.05, cx + 1.05, cy + 1.05, sw=0.35, layer="POT"))
    p.append(LN(cx - 1.05, cy + 1.05, cx + 1.05, cy - 1.05, sw=0.35, layer="POT"))
    p.append(ARC(cx, cy, 4.0, 20, 200, sw=0.24, layer="POT", n=14))
    p.append(T("+", 32.3, 30.2, 2.5, anchor="middle", width=1.5))
    p.append(T("+V ADJ", cx, 39.0, 2.15, anchor="middle", width=7.8))
    # DC OK LED
    p.append(C(cx, 41.7, 1.35, sw=0.3, layer="LED"))
    p.append(C(cx, 41.7, 0.75, sw=0.24, layer="LED"))
    p.append(T("DC OK", cx, 46.2, 2.15, anchor="middle", width=6.6))
    # model title
    p.append(T("NDR-150-24", 2.8, 59.6, 6.0, weight=700, width=35.0))
    # ratings table
    p.append(R(2.0, 62.3, 36.2, 22.7, sw=0.3, rx=0.3, layer="TABLE"))
    p.append(LN(2.0, 74.4, 38.2, 74.4, sw=0.24, layer="TABLE"))
    fs = 2.3
    p.append(T("INPUT:200-240VAC  1.65A", 3.0, 67.4, fs, width=31.5))
    p.append(T("50/60Hz", 37.3, 70.4, 1.85, anchor="end", width=6.6))
    p.append(T("OUTPUT:", 3.0, 72.7, fs, width=10.0))
    p.append(T("24V", 15.8, 72.7, fs, width=5.0))
    p.append(LN(22.6, 71.3, 26.2, 71.3, sw=0.26))
    p.append(LN(22.6, 72.2, 23.5, 72.2, sw=0.26)); p.append(LN(24.4, 72.2, 25.3, 72.2, sw=0.26))
    p.append(T("6.5A", 27.4, 72.7, fs, width=6.6))
    p.append(T("INPUT:100-120VAC  2.6A", 3.0, 78.6, fs, width=31.5))
    p.append(T("50/60Hz", 37.3, 81.5, 1.85, anchor="end", width=6.6))
    p.append(T("OUTPUT:", 3.0, 83.8, fs, width=10.0))
    p.append(T("24V", 15.8, 83.8, fs, width=5.0))
    p.append(LN(22.6, 82.4, 26.2, 82.4, sw=0.26))
    p.append(LN(22.6, 83.3, 23.5, 83.3, sw=0.26)); p.append(LN(24.4, 83.3, 25.3, 83.3, sw=0.26))
    p.append(T("5.2A", 27.4, 83.8, fs, width=6.6))
    # warnings
    for i, ln in enumerate(['"Use copper wire only"', '"Max surrounding air temperature: 50\u00b0C"',
                            '"Install in pollution degree 2 environment"']):
        p.append(T(ln, 2.8, 87.4 + 1.8 * i, 1.25, width=min(34.0, len(ln) * 0.62)))
    # CE / RoHS
    p.append(T("CE", 11.2, 99.3, 5.2, anchor="middle", weight=700, width=8.0))
    p.append(T("RoHS", 26.2, 98.4, 3.4, anchor="middle", weight=700, width=8.2))
    # bottom torque
    p.append(T('"Terminal torque 5 Lb-in"', 22.0, 104.6, 1.6, anchor="middle", width=16.5))
    # bottom labels: earth symbol, N, L
    gx, gy = 11.0, 109.3
    p.append(C(gx, gy, 1.7, sw=0.26, layer="SYMBOL"))
    p.append(LN(gx, gy - 1.0, gx, gy + 0.2, sw=0.24, layer="SYMBOL"))
    p.append(LN(gx - 0.68, gy + 0.2, gx + 0.68, gy + 0.2, sw=0.24, layer="SYMBOL"))
    p.append(LN(gx - 0.42, gy + 0.55, gx + 0.42, gy + 0.55, sw=0.24, layer="SYMBOL"))
    p.append(LN(gx - 0.2, gy + 0.9, gx + 0.2, gy + 0.9, sw=0.22, layer="SYMBOL"))
    p.append(T("N", 20.0, 110.4, 2.6, anchor="middle", width=2.2))
    p.append(T("L", 29.0, 110.4, 2.6, anchor="middle", width=1.6))
    # bottom 3-pos terminal block
    p.append(R(6.5, 112.4, 27.0, 11.3, sw=0.38, rx=0.8, layer="TERMINAL"))
    for i in range(3):
        cx2 = 6.5 + 27.0 * (i + 0.5) / 3.0
        p.append(R(cx2 - 3.7, 113.4, 7.4, 9.3, sw=0.22, rx=0.5, layer="DETAIL"))
        p += scr(cx2, 118.05, 2.45, swc=0.5)
    return p

meta = dict(
    model="NDR-150-24", W=40.0, H=125.2, w_label="40", h_label="125.2",
    notes=[
        "明纬 MEAN WELL NDR-150-24 导轨型开关电源：150W，24V 6.25A（额定）。",
        "外形 宽×高×深 = 40×125.2×113.5 mm（明纬 NDR-150 规格：40*125.2*113.5）。",
        "机身丝印：200-240VAC 1.65A → 24V 6.5A；100-120VAC 2.6A → 24V 5.2A，50/60Hz。",
        "顶部 4 位端子 −V −V +V +V；底部 3 位：⏚（FG）/ N / L，十字槽螺钉。",
        "正面：MW / MEAN WELL 标、+V ADJ 微调（21.6~28.8V）、DC OK 灯、CE / RoHS。",
        "黑白符号版；端子、丝印、电位器与 LED 位置按官方产品图比例测绘，布局定位用。",
        "DIN 导轨 TS-35/7.5 或 15；自然风冷，金属外壳；机壳号 992D 系列。",
    ],
    tb_rows=[
        ("型号", "NDR-150-24", 3.2, 700, "LATIN_B"),
        ("名称 / 品牌", "明纬 MEAN WELL 导轨型开关电源 150W 24V 6.25A", 2.0, 500, "CJK"),
        ("视图 / 比例", "正视图（黑白符号）  1:1", 2.2, 500, "CJK"),
        ("外形尺寸 宽×高×深", "40 × 125.2 × 113.5 mm", 2.35, 600, "LATIN_B"),
        ("数据来源", "MEAN WELL NDR-150 规格 + NDR-150-24 产品图测绘；2026-12-22", 1.85, 400, "CJK"),
    ],
)

prims = ndr150()
r = L.build_sheet(prims, meta, TMP + "/NDR-150-24.svg", TMP + "/NDR-150-24.dxf", mono=True)
for ln in meta["notes"]:
    print("note %.1f %s" % (L.natural_width(ln, "CJK", 2.15 * 0.72), ln[:16]))
print(r)
