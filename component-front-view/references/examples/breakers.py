# -*- coding: utf-8 -*-
"""Schneider Acti9 breakers front views (monochrome symbol style):
iC65N 1P/2P/3P/4P + iC62N 2P 6A RCBO + combined row. Outputs SVG/DXF to ./brk (temp), DWG via accoreconsole.
"""
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts")))
import fvlib as L

TMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "brk")
os.makedirs(TMP, exist_ok=True)
K = "#111111"

def T(s, x, y, fs, anchor="start", width=None, font="SERIF", layer="SILK", rot=0):
    return L.text(s, x, y, fs, fill=K, weight=400, anchor=anchor, font=font, width=width, layer=layer, rot=rot)

def R(x, y, w, h, sw=0.3, rx=0, layer="BODY"):
    return L.rect(x, y, w, h, stroke=K, sw=sw, rx=rx, layer=layer)

def LN(x1, y1, x2, y2, sw=0.28, layer="DETAIL"):
    return L.line(x1, y1, x2, y2, stroke=K, sw=sw, layer=layer)

def scr(cx, cy, r, swc=0.55, layer="SCREW"):
    return [L.circle(cx, cy, r, stroke=K, sw=0.28, layer=layer),
            L.line(cx - r * 0.62, cy, cx + r * 0.62, cy, stroke=K, sw=swc, layer=layer),
            L.line(cx, cy - r * 0.62, cx, cy + r * 0.62, stroke=K, sw=swc, layer=layer)]

def pole(cx, toggle=True, pw=17.7):
    p = []
    # top terminal recess + screw
    p.append(R(cx - 6.2, 3.6, 12.4, 11.2, sw=0.3, rx=1.3, layer="TERMINAL"))
    p += scr(cx, 9.2, 2.35)
    if toggle:
        # trip indicator window
        p.append(R(cx - 6.0, 17.3, 3.2, 3.2, sw=0.28, rx=0.6, layer="DETAIL"))
        p.append(L.circle(cx - 4.4, 18.9, 0.72, stroke=K, sw=0.24, layer="DETAIL"))
        # I / rocker / O
        p.append(T("I", cx, 25.2, 2.5, anchor="middle", width=1.3))
        p.append(R(cx - 5.3, 27.0, 10.6, 18.8, sw=0.36, rx=1.9, layer="HANDLE"))
        p.append(R(cx - 3.9, 29.0, 7.8, 8.2, sw=0.3, rx=1.5, layer="HANDLE"))
        p.append(LN(cx - 2.4, 31.5, cx + 2.4, 31.5, sw=0.28))
        p.append(LN(cx - 2.4, 34.6, cx + 2.4, 34.6, sw=0.28))
        p.append(LN(cx - 4.3, 40.3, cx + 4.3, 40.3, sw=0.26))
        p.append(LN(cx - 4.0, 42.7, cx + 4.0, 42.7, sw=0.22))
        p.append(T("O", cx, 51.8, 2.5, anchor="middle", width=1.6))
    # bottom terminal recess + screw
    p.append(R(cx - 6.2, 79.2, 12.4, 11.2, sw=0.3, rx=1.3, layer="TERMINAL"))
    p += scr(cx, 85.0, 2.35)
    return p

IC65_W = {1: 17.7, 2: 35.4, 3: 53.1, 4: 70.8}

def ic65n(n, rating):
    W = IC65_W[n]; pw = W / n
    p = [R(0, 0, W, 94, sw=0.5, rx=1.4, layer="OUTLINE"),
         R(1.0, 1.0, W - 2.0, 92.0, sw=0.22, rx=1.0, layer="DETAIL")]
    for k in range(1, n):
        p.append(LN(k * pw, 1.0, k * pw, 93.0, sw=0.26))
    for k in range(n):
        p += pole((k + 0.5) * pw)
    label = "IC65N/" + str(n) + "P/" + str(rating) + "A"
    if n == 1:
        p.append(T(label, 7.4, 78.0, 3.5, rot=90))
        p.append(T("C" + str(rating) + " 230V~ 6kA", 13.6, 78.0, 2.0, rot=90))
    else:
        fs = {2: 4.1, 3: 4.4, 4: 4.8}[n]
        p.append(T(label, W / 2, 62.6, fs, anchor="middle", width=W - 3.6))
        p.append(T("C" + str(rating) + "  230/400V~  6000A", W / 2, 68.8, 2.35, anchor="middle", width=W - 4.0))
        p.append(T("Schneider Acti9  6kA", W / 2, 73.5, 2.0, anchor="middle", width=min(W - 6.0, 22.0)))
    return p

def ic62n():
    W, H = 72.0, 94.0
    p = [R(0, 0, W, H, sw=0.5, rx=1.4, layer="OUTLINE"),
         R(1.0, 1.0, W - 2.0, H - 2.0, sw=0.22, rx=1.0, layer="DETAIL")]
    for k in (18.0, 36.0, 54.0):
        p.append(LN(k, 1.0, k, 93.0, sw=0.45 if k == 36.0 else 0.26))
    # two protected poles (modules 1, 2) with toggles
    p += pole(9.0, pw=18.0)
    p += pole(27.0, pw=18.0)
    # leakage module (modules 3, 4): terminal screws only + TEST button + 30mA
    p += pole(45.0, toggle=False, pw=18.0)
    p += pole(63.0, toggle=False, pw=18.0)
    # TEST button
    p.append(R(41.8, 17.4, 10.4, 6.0, sw=0.35, rx=1.5, layer="HANDLE"))
    p.append(T("T", 47.0, 22.0, 3.0, anchor="middle", width=2.0))
    p.append(T("TEST", 47.0, 27.3, 2.2, anchor="middle", width=5.8))
    # leakage trip indicator window
    p.append(R(58.0, 17.6, 3.4, 3.4, sw=0.28, rx=0.6, layer="DETAIL"))
    p.append(L.circle(59.7, 19.3, 0.8, stroke=K, sw=0.24, layer="DETAIL"))
    # residual current marking
    p.append(T("I\u0394n", 54.0, 38.8, 2.3, anchor="middle", width=3.6))
    p.append(T("30mA", 54.0, 45.6, 4.2, anchor="middle", width=14.5))
    p.append(LN(47.0, 48.6, 61.0, 48.6, sw=0.24))
    # main labels
    p.append(T("IC62N/2P/6A", 30.5, 62.6, 4.4, anchor="middle", width=27.5))
    p.append(T("\u6f0f\u4fdd", 59.5, 62.8, 4.0, anchor="middle", font="CJK", width=8.4))
    p.append(T("C6  230V~  30mA  6000A", 36.0, 68.8, 2.35, anchor="middle", width=60.0))
    p.append(T("Schneider Acti9  RCBO  6kA", 36.0, 73.5, 2.0, anchor="middle", width=44.0))
    return p

def shift(prims, dx):
    out = []
    for p in prims:
        q = dict(p)
        t = q["t"]
        if t in ("rect", "text"):
            q["x"] = q["x"] + dx
        elif t == "line":
            q["x1"] += dx; q["x2"] += dx
        elif t == "circle":
            q["cx"] += dx
        elif t == "poly":
            q["pts"] = [(x + dx, y) for x, y in q["pts"]]
        out.append(q)
    return out

def meta_iC65(n, rating):
    W = IC65_W[n]
    return dict(
        model="iC65N " + str(n) + "P C" + str(rating) + "A", W=W, H=94.0, w_label=("%g" % W), h_label="94",
        chain=([k * W / n for k in range(n + 1)], ["17.7"] * n) if n > 1 else None,
        notes=[
            "外形 宽×高×深 = %g×94×78.5 mm（施耐德 Acti9 iC65N %dP，官方数据表）；单位 mm，1:1。" % (W, n),
            "极宽 17.7 mm（每极 2 个 9 mm 模数）；%dP = %g mm；DIN 35 mm 导轨卡装，上下隧道式接线端子。" % (n, W),
            "标注 IC65N/%dP/%dA（与截图一致）；曲线按常用 C%d 标注；Icn 6 kA，Ue 230/400V~，50/60Hz。" % (n, rating, rating),
            "正面要素：每极手柄（I 合 / O 分）、脱扣指示窗、上下端子螺钉与模数分隔线；黑白符号风格。",
            "手柄、窗口与丝印位置按官方产品图与尺寸图示意；脱扣曲线截图未标注，若为 B/D 曲线请告知改注。",
        ],
        tb_rows=[
            ("型号", "IC65N/%dP/%dA" % (n, rating), 3.2, 700, "LATIN_B"),
            ("名称 / 品牌", "施耐德 Acti9 iC65N 小型断路器 %dP %dA" % (n, rating), 2.15, 500, "CJK"),
            ("视图 / 比例", "正视图（黑白符号）  1:1", 2.2, 500, "CJK"),
            ("外形尺寸 宽×高×深", "%g × 94 × 78.5 mm" % W, 2.5, 600, "LATIN_B"),
            ("数据来源", "Schneider Electric iC65N 官方数据表尺寸图（A9F18206 / A9I18440）+ 产品图；2026-12-21", 1.95, 400, "CJK"),
        ],
    )

META_65 = [
    ("IC65N-4P-40A", 4, 40), ("IC65N-3P-20A", 3, 20), ("IC65N-1P-10A", 1, 10), ("IC65N-2P-16A", 2, 16),
]
META_62 = dict(
    model="iC62N 2P 6A 漏保", W=72.0, H=94.0, w_label="72", h_label="94",
    chain=([0.0, 18.0, 36.0, 54.0, 72.0], ["18", "18", "18", "18"]),
    notes=[
        "外形 按 72×94×78.5 mm 绘制（4 模数宽，与截图中 4 倍单极宽度一致）；iC62N 官方尺寸页未检索到，以实物为准。",
        "iC62N 2P 6A 漏保（RCBO）：C6，额定剩余动作电流 30 mA，Icn 6 kA，230V~，DIN 35 mm 导轨卡装。",
        "正面：2 个保护极手柄（I/O）、试验按钮 T / TEST、漏电动作指示窗、IΔn 30mA 标识、上下 4 列端子螺钉。",
        "模数按单极 18 mm 折算（与图中比例一致）；若现场为 36/54 mm 宽的其它漏保型号请告知重出。",
        "漏电模块与手柄、按钮、丝印位置按同类 Acti9 RCBO 产品图示意；黑白符号风格，接线以实物为准。",
    ],
    tb_rows=[
        ("型号", "IC62N 2P 6A 30mA", 3.2, 700, "LATIN_B"),
        ("名称 / 品牌", "施耐德 Acti9 iC62N 剩余电流动作断路器 2P 6A 30mA（漏保）", 2.1, 500, "CJK"),
        ("视图 / 比例", "正视图（黑白符号）  1:1", 2.2, 500, "CJK"),
        ("外形尺寸 宽×高×深", "72 × 94 × 78.5 mm（按图比例，待实物核对）", 2.2, 600, "CJK"),
        ("数据来源", "截图比例 + 施耐德 Acti9 RCBO 产品资料对照（iC62N 官方尺寸未获取）；2026-12-21", 1.95, 400, "CJK"),
    ],
)

META_ROW = dict(
    model="配电空开组（截图行）", W=266.7, H=94.0, w_label="266.7", h_label="94",
    chain=([0.0, 70.8, 123.9, 141.6, 159.3, 194.7, 266.7], ["70.8", "53.1", "17.7", "17.7", "35.4", "72"]),
    notes=[
        "按截图从左到右排列：IC65N/4P/40A（-1）、IC65N/3P/20A（-2）、IC65N/1P/10A、IC65N/1P/10A、IC65N/2P/16A（5）、IC62N/2P/6A 漏保。",
        "宽×高：iC65N 4P 70.8 / 3P 53.1 / 1P 17.7 / 2P 35.4 × 94；iC62N 2P 漏保 72 × 94（按截图 4 模数比例）；均 DIN 35 mm 导轨。",
        "iC65N 尺寸为施耐德官方数据表；各极间无间隙并排安装（9 mm 模数，每极 17.7 mm 实体 + 两侧间隙）。",
        "iC62N 2P 6A 30mA 漏保按 4 模数宽绘制，其官方尺寸未检索到，布置定位请以实物核对。",
        "本图为符号风格正视图组合（黑白线稿），细部手柄/丝印为示意；单件详图见同目录各单型号 DWG。",
    ],
    tb_rows=[
        ("型号", "IC65N x5 + IC62N x1", 3.2, 700, "LATIN_B"),
        ("名称 / 品牌", "施耐德 Acti9 终端配电空开组（按截图行排列）", 2.15, 500, "CJK"),
        ("视图 / 比例", "正视图（黑白符号）  1:1", 2.2, 500, "CJK"),
        ("组合尺寸 宽×高", "266.7 × 94 mm（含 2×1P 10A）", 2.5, 600, "CJK"),
        ("数据来源", "Schneider Electric iC65N 数据表 + 截图比例 + 同类 RCBO 资料；2026-12-21", 1.95, 400, "CJK"),
    ],
)

if __name__ == "__main__":
    outs = []
    for name, n, rt in META_65:
        outs.append((name, ic65n(n, rt), meta_iC65(n, rt)))
    outs.append(("IC62N-2P-6A-RCBO", ic62n(), META_62))
    # row: 4P40A, 3P20A, 1P10A, 1P10A, 2P16A, RCBO
    row_devs = [ic65n(4, 40), ic65n(3, 20), ic65n(1, 10), ic65n(1, 10), ic65n(2, 16), ic62n()]
    row = []
    x = 0.0
    for d in row_devs:
        row += shift(d, x)
        x += (d[0]["w"] if d[0]["t"] == "rect" else 0.0)
    outs.append(("BREAKERS-ROW", row, META_ROW))
    for name, prims, meta in outs:
        r = L.build_sheet(prims, meta, os.path.join(TMP, name + ".svg"), os.path.join(TMP, name + ".dxf"), mono=True)
        print(name, r, "prims", len(prims))
