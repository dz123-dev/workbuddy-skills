# -*- coding: utf-8 -*-
"""4 devices front views (monochrome symbol style): WDR-240-24, 12025 fan, CW4L2-10A-S(005), VCF0C."""
import os, sys, math
sys.path.insert(0, r"C:/Users/20504/.workbuddy/skills/component-front-view/scripts")
import fvlib as L

TMP = r"C:/Users/20504/AppData/Local/Temp/q4/out"
K = "#111111"

def T(s, x, y, fs, anchor="start", width=None, font="SERIF", layer="SILK", rot=0, weight=400):
    return L.text(s, x, y, fs, fill=K, weight=weight, anchor=anchor, font=font, width=width, layer=layer, rot=rot)

def R(x, y, w, h, sw=0.3, rx=0, layer="BODY"):
    return L.rect(x, y, w, h, stroke=K, sw=sw, rx=rx, layer=layer)

def LN(x1, y1, x2, y2, sw=0.28, layer="DETAIL"):
    return L.line(x1, y1, x2, y2, stroke=K, sw=sw, layer=layer)

def C(cx, cy, r, sw=0.28, layer="DETAIL"):
    return L.circle(cx, cy, r, stroke=K, sw=sw, layer=layer)

def ARC(cx, cy, r, a0, a1, sw=0.25, layer="DETAIL", n=24):
    pts = [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
            cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    return L.poly(pts, stroke=K, sw=sw, close=False, layer=layer)

def scr(cx, cy, r, swc=0.5, layer="SCREW"):
    return [C(cx, cy, r, sw=0.3, layer=layer),
            LN(cx - r * 0.62, cy, cx + r * 0.62, cy, sw=swc, layer=layer),
            LN(cx, cy - r * 0.62, cx, cy + r * 0.62, sw=swc, layer=layer)]

# ------------------------------------------------------------------ 1. WDR-240-24
def wdr240():
    W, H = 63.0, 125.2
    p = [R(0, 0, W, H, sw=0.5, rx=1.8, layer="OUTLINE"),
         R(0.9, 0.9, W - 1.8, H - 1.8, sw=0.22, rx=1.4, layer="DETAIL")]
    # top 6-pos terminal block
    p.append(R(8.0, 7.4, 46.5, 13.2, sw=0.38, rx=0.8, layer="TERMINAL"))
    p.append(R(9.1, 8.5, 44.3, 11.0, sw=0.22, rx=0.5, layer="DETAIL"))
    for i in range(6):
        cx = 8.0 + 46.5 * (i + 0.5) / 6.0
        p += scr(cx, 14.0, 2.7, swc=0.5)
    for i, s in zip((2, 3, 4, 5), ("+V", "+V", "-V", "-V")):
        p.append(T(s, 8.0 + 46.5 * (i + 0.5) / 6.0, 24.8, 2.2, anchor="middle", width=3.4))
    # DC OK relay contact symbol under pins 1-2
    p.append(C(13.0, 22.8, 0.9, sw=0.25)); p.append(C(19.0, 22.8, 0.9, sw=0.25))
    p.append(LN(13.7, 22.4, 18.6, 20.6, sw=0.3))
    p.append(T("DC OK", 16.0, 27.8, 2.2, anchor="middle", width=8.6))
    p.append(T('"Terminal torque 7 Lb-in"', 57.3, 28.2, 1.50, anchor="end", width=19.0))
    # MEAN WELL logo box
    p.append(R(6.2, 33.6, 17.4, 9.8, sw=0.45, rx=0.4, layer="LOGO"))
    p.append(R(7.0, 34.4, 15.8, 4.7, sw=0.22, rx=0.2, layer="LOGO"))
    p.append(T("MW", 14.9, 38.7, 4.5, anchor="middle", weight=700, width=12.0))
    p.append(T("MEAN WELL", 14.9, 42.3, 1.70, anchor="middle", weight=700, width=12.8))
    # +V ADJ trim pot
    cx, cy = 46.8, 36.4
    p.append(C(cx, cy, 3.2, sw=0.35, layer="POT"))
    p.append(C(cx, cy, 2.3, sw=0.25, layer="POT"))
    p.append(LN(cx - 1.4, cy - 1.4, cx + 1.4, cy + 1.4, sw=0.35))
    p.append(LN(cx - 1.4, cy + 1.4, cx + 1.4, cy - 1.4, sw=0.35))
    p.append(ARC(cx, cy, 4.6, 20, 200, sw=0.25, layer="POT", n=14))
    p.append(T("+", 52.6, 34.4, 2.6, anchor="middle", width=1.6))
    p.append(T("+V ADJ", cx, 44.4, 2.2, anchor="middle", width=8.2))
    # DC OK LED
    p.append(C(46.8, 48.8, 1.7, sw=0.3, layer="LED"))
    p.append(C(46.8, 48.8, 0.95, sw=0.25, layer="LED"))
    p.append(T("DC OK", 46.8, 54.6, 2.2, anchor="middle", width=8.6))
    # wave boundary
    wave = [(0, 58.2), (2, 55.5), (4.5, 53.0), (8, 51.7), (12, 51.3), (17, 51.4), (22, 52.1),
            (28, 53.6), (34, 55.1), (40, 56.3), (46, 57.2), (52, 57.9), (58, 58.3), (63, 58.4)]
    p.append(L.poly(wave, stroke=K, sw=0.38, close=False, layer="WAVE"))
    # model title
    p.append(T("WDR-240-24", 8.6, 65.2, 4.7, weight=600, width=36.0))
    # input / output
    p.append(T("INPUT: 200-500VAC  2.0A", 8.6, 71.4, 2.3, width=34.0))
    p.append(T("50/60Hz", 57.9, 71.4, 2.05, anchor="end", width=10.0))
    p.append(T("OUTPUT:", 8.6, 75.5, 2.3, width=12.5))
    p.append(T("24V", 25.4, 75.5, 2.3, width=5.8))
    p.append(LN(33.3, 74.0, 37.3, 74.0, sw=0.28))
    p.append(LN(33.3, 75.0, 34.4, 75.0, sw=0.28)); p.append(LN(35.3, 75.0, 36.4, 75.0, sw=0.28))
    p.append(T("10A", 39.6, 75.5, 2.3, width=6.0))
    # warnings
    warns = ['"Use copper wire only, Min 75\u00b0C"',
             '"Maximum surrounding air temperature: 50\u00b0C"',
             '"Install in a pollution degree 2 environment"']
    for i, ln in enumerate(warns):
        p.append(T(ln, 8.9, 79.5 + 2.35 * i, 1.62, width=min(46.0, 0.80 * len(ln))))
    # company block
    comp = ["MEAN WELL ENTERPRISES CO., LTD.", "No. 28, Wuquan 3rd Rd., Wugu Dist.,",
            "New Taipei City 24891, Taiwan", "Manual: www.meanwell.com/manual.html"]
    for i, ln in enumerate(comp):
        p.append(T(ln, 8.9, 88.9 + 1.85 * i, 1.42, width=min(39.0, 0.78 * len(ln))))
    # certification marks
    p.append(T("EAC", 21.0, 100.4, 3.2, anchor="middle", weight=700, width=8.0))
    p.append(C(29.8, 99.2, 2.0, sw=0.25, layer="MARK"))
    p.append(T("10", 29.8, 99.9, 1.8, anchor="middle", weight=700, width=2.6))
    p.append(T("CE", 38.4, 100.5, 3.8, anchor="middle", weight=700, width=7.6))
    p.append(C(47.4, 99.0, 2.3, sw=0.25, layer="MARK"))
    p.append(T("UL", 47.4, 99.8, 1.9, anchor="middle", weight=700, width=3.2))
    p.append(T("LISTED", 47.4, 102.1, 1.05, anchor="middle", width=5.0))
    # MW02 / MADE IN CHINA
    p.append(T("MW02", 26.0, 107.4, 2.1, width=8.4))
    p.append(T("MADE IN CHINA", 46.0, 107.4, 2.1, anchor="middle", width=18.5))
    # bottom labels
    gx, gy = 18.25, 111.0
    p.append(C(gx, gy, 1.8, sw=0.25, layer="MARK"))
    p.append(LN(gx - 0.9, gy + 0.4, gx + 0.9, gy + 0.4, sw=0.25))
    p.append(LN(gx - 0.55, gy + 0.9, gx + 0.55, gy + 0.9, sw=0.25))
    p.append(LN(gx, gy - 1.0, gx, gy + 0.4, sw=0.25))
    p.append(T("L2", 27.75, 112.4, 2.3, anchor="middle", width=3.2))
    p.append(T("L1", 37.25, 112.4, 2.3, anchor="middle", width=3.2))
    # bottom 3-pos terminal block
    p.append(R(13.5, 114.8, 28.5, 8.4, sw=0.38, rx=0.8, layer="TERMINAL"))
    for i in range(3):
        cx = 18.25 + 9.5 * i
        p.append(R(cx - 3.6, 115.7, 7.2, 6.6, sw=0.22, rx=0.5, layer="DETAIL"))
        p += scr(cx, 119.0, 2.4, swc=0.5)
    p.append(T('"Terminal torque', 43.4, 117.6, 1.45, width=14.5))
    p.append(T('9 Lb-in"', 43.4, 120.0, 1.45, width=8.6))
    return p

# ------------------------------------------------------------------ 2. 12025 fan
def fan120():
    cx = cy = 60.0
    p = [R(0, 0, 120, 120, sw=0.5, rx=5.0, layer="OUTLINE"),
         R(1.6, 1.6, 116.8, 116.8, sw=0.22, rx=4.2, layer="DETAIL")]
    p.append(C(cx, cy, 56.0, sw=0.45, layer="OUTLINE"))
    p.append(C(cx, cy, 54.4, sw=0.22, layer="DETAIL"))
    for hx, hy in ((7.5, 7.5), (112.5, 7.5), (7.5, 112.5), (112.5, 112.5)):
        p.append(C(hx, hy, 3.3, sw=0.28, layer="FRAME"))
        p.append(C(hx, hy, 2.2, sw=0.38, layer="HOLE"))
        dx, dy = cx - hx, cy - hy
        dd = math.hypot(dx, dy)
        t1, t2 = 3.3 / dd, (dd - 56.4) / dd
        if t2 > t1:
            p.append(LN(hx + dx * t1, hy + dy * t1, hx + dx * t2, hy + dy * t2, sw=0.22, layer="FRAME"))
    n = 7
    ri, ro = 20.5, 54.0
    sweep, win, wout = 30.0, 20.0, 33.0
    for k in range(n):
        th = k * 360.0 / n - 90.0
        pts = []
        # trailing (left) edge: spiral from hub to rim
        for i in range(0, 11):
            t = i / 10.0
            r = ri + (ro - ri) * t
            a = math.radians(th + sweep * t)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        # outer arc
        for i in range(1, 7):
            a = math.radians(th + sweep + wout * i / 6.0)
            pts.append((cx + ro * math.cos(a), cy + ro * math.sin(a)))
        # leading (right) edge back to hub
        for i in range(10, -1, -1):
            t = i / 10.0
            r = ri + (ro - ri) * t
            a = math.radians(th + sweep * t + win + (wout - win) * t)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        # inner arc
        for i in range(1, 4):
            a = math.radians(th + win * (1 - i / 4.0))
            pts.append((cx + ri * math.cos(a), cy + ri * math.sin(a)))
        p.append(L.poly(pts, stroke=K, sw=0.3, close=True, layer="BLADE"))
    p.append(C(cx, cy, 21.0, sw=0.5, layer="HUB"))
    p.append(C(cx, cy, 19.0, sw=0.25, layer="HUB"))
    p.append(T("DC24V", cx, cy - 2.6, 2.6, anchor="middle", weight=700, width=15.0))
    p.append(T("12025", cx, cy + 1.6, 2.4, anchor="middle", width=11.0))
    p.append(T("SLEEVE", cx, cy + 5.4, 1.8, anchor="middle", width=10.5))
    return p

# ------------------------------------------------------------------ 3. CW4L2-10A-S(005)
def cw4l2():
    p = []
    for (x, y) in ((0, 0), (88.25, 0), (0, 47), (88.25, 47)):
        p.append(R(x, y, 15.75, 9.0, sw=0.5, rx=2.8, layer="OUTLINE"))
    for hx, hy in ((9.75, 4.5), (94.25, 4.5), (9.75, 51.5), (94.25, 51.5)):
        p.append(C(hx, hy, 2.0, sw=0.38, layer="HOLE"))
    p.append(R(15.75, 9.0, 72.5, 38.0, sw=0.55, rx=2.0, layer="OUTLINE"))
    for bx in (3.5, 88.25):
        p.append(R(bx, 11.0, 12.25, 34.0, sw=0.45, rx=0.8, layer="TERMINAL"))
        for yy in (12.2, 22.4, 32.6, 42.8):
            p.append(LN(bx + 0.4, yy, bx + 11.85, yy, sw=0.24))
            p.append(LN(bx + 0.4, yy + 1.2, bx + 11.85, yy + 1.2, sw=0.24))
        for sy in (18.0, 28.2, 38.4):
            p += scr(bx + 6.125, sy, 3.0, swc=0.55)
    # label
    p.append(R(20.5, 12.6, 63.0, 30.8, sw=0.3, rx=1.0, layer="LABEL"))
    p.append(T("YUNSANDA  源胜达", 52.0, 17.0, 2.1, anchor="middle", width=30.0, font="CJK"))
    p.append(T("CW4L2-10A-S(005)", 52.0, 22.2, 3.2, anchor="middle", weight=700, width=42.0))
    p.append(T("EMI POWER FILTER  10A  250VAC  50/60Hz", 52.0, 26.4, 1.65, anchor="middle", width=50.0))
    # simplified schematic: L N -> coils -> Cx -> coils -> L' N', PE to ground
    y1, y2 = 32.8, 36.6
    for yy in (y1, y2):
        p.append(LN(28.6, yy, 30.2, yy, sw=0.24))
        for k in range(2):
            x0 = 30.2 + k * 3.4
            p.append(ARC(x0 + 1.7, yy, 1.7, 180, 360, sw=0.24, layer="SCHEM", n=10))
        p.append(LN(37.0, yy, 38.8, yy, sw=0.24))
    p.append(R(38.8, y1 - 0.6, 2.2, (y2 - y1) + 1.2, sw=0.24, layer="SCHEM"))
    for yy in (y1, y2):
        p.append(LN(41.0, yy, 42.6, yy, sw=0.24))
        for k in range(2):
            x0 = 42.6 + k * 3.4
            p.append(ARC(x0 + 1.7, yy, 1.7, 180, 360, sw=0.24, layer="SCHEM", n=10))
        p.append(LN(49.4, yy, 56.2, yy, sw=0.24))
    p.append(T("L", 27.6, y1 + 0.7, 1.9, anchor="end", width=1.3))
    p.append(T("N", 27.6, y2 + 0.7, 1.9, anchor="end", width=1.3))
    p.append(T("L'", 57.1, y1 + 0.7, 1.9, anchor="start", width=1.8))
    p.append(T("N'", 57.1, y2 + 0.7, 1.9, anchor="start", width=1.8))
    # Cy + ground branch from N line
    p.append(LN(46.0, y2, 46.0, y2 + 2.4, sw=0.22))
    p.append(LN(44.5, y2 + 2.4, 47.5, y2 + 2.4, sw=0.26))
    p.append(LN(45.0, y2 + 3.1, 47.0, y2 + 3.1, sw=0.24))
    p.append(LN(45.5, y2 + 3.8, 46.5, y2 + 3.8, sw=0.22))
    p.append(T("螺丝固定 · 3 位端子台 ×2 · M4", 52.0, 42.6, 1.65, anchor="middle", font="CJK", width=36.0))
    return p

# ------------------------------------------------------------------ 4. VCF0C
def vcf0c():
    p = [R(2.5, 0, 55.0, 74.0, sw=0.45, rx=2.0, layer="BODY"),
         R(0, 7.0, 60.0, 60.0, sw=0.55, rx=3.0, layer="OUTLINE"),
         R(2.1, 9.1, 55.8, 55.8, sw=0.28, rx=2.0, layer="PANEL")]
    # markings
    p.append(T("I", 27.0, 15.0, 4.3, anchor="middle", weight=700, width=2.4))
    p.append(T("On", 33.2, 14.8, 2.5, anchor="middle", width=5.4))
    p.append(T("Off", 6.0, 35.4, 2.5, anchor="middle", width=4.2))
    p.append(T("O", 6.0, 41.2, 3.8, anchor="middle", weight=700, width=4.2))
    # red rotary hub
    hcx, hcy, hR = 30.0, 38.6, 22.0
    p.append(C(hcx, hcy, hR, sw=0.5, layer="HANDLE"))
    p.append(C(hcx, hcy, hR - 1.5, sw=0.25, layer="HANDLE"))
    # handle bar (horizontal, OFF position -> pointing right)
    p.append(R(17.0, 45.4, 38.2, 6.4, sw=0.5, rx=3.2, layer="HANDLE"))
    p.append(R(21.4, 47.8, 30.4, 1.7, sw=0.22, rx=0.85, layer="HANDLE"))
    # padlock tab
    p.append(R(9.4, 44.0, 8.6, 9.2, sw=0.5, rx=1.6, layer="HANDLE"))
    p.append(L.poly([(16.4, 46.3), (12.3, 48.6), (16.4, 50.9)], stroke=K, sw=0.35, close=True, layer="HANDLE"))
    # brand
    p.append(T("Schneider", 4.6, 62.0, 2.3, weight=700, width=11.2))
    p.append(T("Electric", 8.8, 64.5, 1.45, width=6.6))
    return p

# ------------------------------------------------------------------ sheet metas
def build(name, prims, meta):
    d = os.path.join(TMP, name)
    os.makedirs(d, exist_ok=True)
    svg = os.path.join(d, name + ".svg"); dxf = os.path.join(d, name + ".dxf")
    r = L.build_sheet(prims, meta, svg, dxf, mono=True)
    # notes width check
    for ln in meta["notes"]:
        nw = L.natural_width(ln, "CJK", 2.15 * 0.72)
        if nw > 88:
            print("  !! note too wide", round(nw, 1), ln)
    print(name, r)
    return svg, dxf

build("WDR-240-24", wdr240(), dict(
    model="WDR-240-24", W=63.0, H=125.2, w_label="63", h_label="125.2",
    notes=[
        "外形 宽×高×深 = 63×125.2×113.5 mm（明纬 WDR-240-24 官方规格书）。",
        "240W / 24V 10A；输入 180~550VAC 宽范围（机身丝印 200-500VAC）。",
        "顶部 6 位端子：1-2 = DC OK 继电器触点，3-4 = +V，5-6 = -V。",
        "底部 3 位端子：FG（接地）/ L2 / L1；微调 +V ADJ 范围 24~28V。",
        "黑白符号版；端子、LED、丝印按官方产品图比例测绘，供布局定位。",
        "导轨 TS-35/7.5 或 TS-35/15；左右留 5 mm、上 40 / 下 20 mm 间隙。",
    ],
    tb_rows=[
        ("型号", "WDR-240-24", 3.2, 700, "LATIN_B"),
        ("名称 / 品牌", "明纬 MEAN WELL 导轨型开关电源 240W 24V 10A", 2.05, 500, "CJK"),
        ("视图 / 比例", "正视图（黑白符号）  1:1", 2.2, 500, "CJK"),
        ("外形尺寸 宽×高×深", "63 × 125.2 × 113.5 mm", 2.4, 600, "LATIN_B"),
        ("数据来源", "MEAN WELL WDR-240 官方规格书 + 官方产品图；2026-12-21", 1.9, 400, "CJK"),
    ],
))

build("FAN-12025-DC24V", fan120(), dict(
    model="FAN 12025 DC24V", W=120.0, H=120.0, w_label="120", h_label="120",
    chain=([0, 7.5, 112.5, 120], ["7.5", "105", "7.5"]),
    notes=[
        "截图标注：散热风扇 -22，120×120×25，DC24V，含油（数量 2）。",
        "通用 12025 直流风扇：外形 120×120×25 mm，安装孔 4×φ4.3。",
        "安装孔距 105×105 mm（孔心距边 7.5）；含油轴承（SLEEVE）。",
        "7 叶扇叶、轮毂 φ44、圆形风口 φ112（按通用 12025 比例示意）。",
        "图为进风侧正视图；引线与标签在背面，未画出。",
        "未指定品牌（台达 / 建准 / 永立等 12025 外形相同），需按品牌可再出。",
    ],
    tb_rows=[
        ("型号", "FAN 12025 DC24V（含油）", 3.2, 700, "CJK"),
        ("名称 / 标注", "散热风扇 -22  120×120×25  DC24V  2 台", 2.05, 500, "CJK"),
        ("视图 / 比例", "正视图（进风侧，黑白符号）  1:1", 2.2, 500, "CJK"),
        ("外形尺寸 宽×高×深", "120 × 120 × 25 mm", 2.4, 600, "LATIN_B"),
        ("数据来源", "通用 12025 规格（截图参数）+ 标准件比例；2026-12-21", 1.9, 400, "CJK"),
    ],
))

build("CW4L2-10A-S005", cw4l2(), dict(
    model="CW4L2-10A-S(005)", W=104.0, H=56.0, w_label="104", h_label="56",
    chain=([0, 3.5, 15.75, 88.25, 100.5, 104], ["3.5", "12.25", "72.5", "12.25", "3.5"]),
    notes=[
        "源胜达 YUNSANDA CW4L2-10A-S(005) 单相双极 EMI 滤波器，端子排接线。",
        "外形 宽×高×深 = 104×56×45 mm（官方尺寸图 A18：104 / 56 外形，45 侧宽）。",
        "本体 72.5×38，两端 3 位 M4 端子排（高 34），四角安装耳 φ4.0。",
        "安装孔水平孔距 84.5±0.5（距两端 9.75）；竖向按耳高居中推算 47。",
        "额定 10A / 250VAC 50/60Hz，漏电流 <0.5mA，螺丝固定，B9 电路。",
        "黑白符号版；面板标签按官方产品图示意（含滤波电路简图），布局定位用。",
    ],
    tb_rows=[
        ("型号", "CW4L2-10A-S(005)", 3.2, 700, "LATIN_B"),
        ("名称 / 品牌", "源胜达 YUNSANDA 双极 EMI 电源滤波器 10A", 2.05, 500, "CJK"),
        ("视图 / 比例", "正视图（黑白符号）  1:1", 2.2, 500, "CJK"),
        ("外形尺寸 宽×高×深", "104 × 56 × 45 mm", 2.4, 600, "LATIN_B"),
        ("数据来源", "YUNSANDA CW4L2 系列规格书尺寸图 A18 + 产品图；2026-12-21", 1.85, 400, "CJK"),
    ],
))

build("VCF0C", vcf0c(), dict(
    model="VCF0C (V0C+KCF1PZC)", W=60.0, H=74.0, w_label="60", h_label="74",
    chain=([0, 2.5, 57.5, 60], ["2.5", "55", "2.5"]),
    notes=[
        "施耐德 TeSys Vario 负荷开关 VCF0C = 本体 V0C + 手柄面板 KCF1PZC，3P 25A。",
        "本体 V0C：宽×高×深 = 55×74×60 mm；面板 KCF1PZC：60×60 mm。",
        "面板居中覆盖本体，正面总外形 60×74；操作孔 φ22.5，4 螺钉固定。",
        "红色旋转手柄可挂锁（1~3 把）；图示为分闸位（手柄水平指向右）。",
        "额定 690VAC / 25A，3NO；AC-23A 400V 7.5kW；Icw 300A/1s；IP20。",
        "截图 KCF1P2C 即 KCF1PZC；节点号 -20 为图纸标注，未画入符号。",
    ],
    tb_rows=[
        ("型号", "VCF0C (V0C+KCF1PZC)", 3.0, 700, "LATIN_B"),
        ("名称 / 品牌", "施耐德 TeSys Vario 负荷开关 3P 25A", 2.05, 500, "CJK"),
        ("视图 / 比例", "正视图（黑白符号）  1:1", 2.2, 500, "CJK"),
        ("外形尺寸 宽×高（总成）", "60 × 74 mm（本体 55×74×60）", 2.3, 600, "CJK"),
        ("数据来源", "Schneider V0C / KCF1PZC 官方数据 + 产品图；2026-12-21", 1.9, 400, "CJK"),
    ],
))
