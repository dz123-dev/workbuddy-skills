# -*- coding: utf-8 -*-
"""RPM22BD + RPZF2 front view (mono symbol style), regenerated 2026-12-22."""
import os, sys
sys.path.insert(0, r"C:/Users/20504/.workbuddy/skills/component-front-view/scripts")
import fvlib as L

TMP = r"C:/Users/20504/AppData/Local/Temp/q6/out/RPM22BD-RPZF2"
os.makedirs(TMP, exist_ok=True)
K = "#111111"

def scr(cx, cy, r, swc=0.62, layer="SCREW"):
    return [L.circle(cx, cy, r, stroke=K, sw=0.28, layer=layer),
            L.line(cx - r * 0.62, cy, cx + r * 0.62, cy, stroke=K, sw=swc, layer=layer),
            L.line(cx, cy - r * 0.62, cx, cy + r * 0.62, stroke=K, sw=swc, layer=layer)]

def T(s, x, y, fs, anchor="start", width=None, layer="SILK", weight=400):
    return L.text(s, x, y, fs, fill=K, weight=weight, anchor=anchor, font="SERIF", width=width, layer=layer)

def R(x, y, w, h, sw=0.3, rx=0, layer="BODY"):
    return L.rect(x, y, w, h, stroke=K, sw=sw, rx=rx, layer=layer)

def LN(x1, y1, x2, y2, sw=0.28, layer="DETAIL"):
    return L.line(x1, y1, x2, y2, stroke=K, sw=sw, layer=layer)

def rpm():
    p = [R(0, 0, 30, 80, sw=0.5, layer="OUTLINE")]
    # top terminal band 2 x 2
    p.append(LN(0, 19.6, 30, 19.6, sw=0.32))
    for cx in (5.5, 24.5):
        for cy in (6.4, 14.2):
            p += scr(cx, cy, 2.35)
    # relay body rounded box: 21 x 39 (x 4.5..25.5, y 20.1..59.1)
    p.append(R(4.5, 20.1, 21.0, 39.0, sw=0.35, rx=2.6, layer="BODY"))
    p.append(T("RPM22BD", 6.4, 28.6, 4.2, width=15.6))
    p.append(T("24VDC", 6.4, 34.8, 3.1, width=10.6))
    p.append(T("15A", 6.4, 48.6, 4.4, weight=700, width=7.4))
    # LED target symbol bottom-right (two rings + centre dot), aligned with 15A row
    p.append(L.circle(20.2, 47.2, 2.7, stroke=K, sw=0.32, layer="LED"))
    p.append(L.circle(20.2, 47.2, 1.5, stroke=K, sw=0.3, layer="LED"))
    p.append(L.circle(20.2, 47.2, 0.5, stroke=K, sw=0.55, layer="LED"))
    # lockable test button (circle-cross) above LED
    p += scr(20.2, 39.4, 2.1, swc=0.5, layer="BUTTON")
    # bottom terminal band 2 x 2
    p.append(LN(0, 59.6, 30, 59.6, sw=0.32))
    for cx in (5.5, 24.5):
        for cy in (65.0, 73.0):
            p += scr(cx, cy, 2.35)
    # DIN release clip outline
    p.append(R(11.0, 77.2, 8.0, 2.4, sw=0.3, rx=0.5, layer="CLIP"))
    return p

META_RPM = dict(
    model="RPM22BD + RPZF2", W=30.0, H=80.0, w_label="30", h_label="80",
    chain=([5.5, 24.5], ["19"]),
    notes=[
        "组合外形：插座 30×80、继电器面板 21×39、组合深约 76 mm；单位 mm，1:1。",
        "黑白符号：插座轮廓 + 上下 2×2 圈十端子 + 21×39 铭牌框（RPM22BD/24VDC/15A）。",
        "RPZF2：2 C/O 底座 16 A / <250 V，M3.5 螺钉压接，35 mm DIN 导轨/面板安装。",
        "RPM22BD：2 C/O 15A，线圈 24VDC，带可锁测试按钮与 LED（圈十 + 同心圆点）。",
        "上排端子列距 19（官方）；下排约 26，端子行为示意，开孔以实物为准。",
    ],
    tb_rows=[
        ("型号", "RPM22BD + RPZF2", 3.2, 700, "LATIN_B"),
        ("名称 / 品牌", "插拔式功率继电器 24VDC 15A + 2 C/O 底座 · Schneider Electric", 2.1, 500, "CJK"),
        ("视图 / 比例", "正视图（黑白符号）  1:1", 2.2, 500, "CJK"),
        ("外形尺寸 W×H", "30×80 mm（插座）/ 21×39 mm（继电器）", 2.2, 600, "CJK"),
        ("数据来源", "Schneider RPZF2 数据表尺寸图 + RPM22BD 产品数据 + 官方产品图；2026-12-22", 1.95, 400, "CJK"),
    ],
)

prims = rpm()
r = L.build_sheet(prims, META_RPM, TMP + "/RPM22BD-RPZF2.svg", TMP + "/RPM22BD-RPZF2.dxf", mono=True)
for ln in META_RPM["notes"]:
    print("note %.1f %s" % (L.natural_width(ln, "CJK", 2.15 * 0.72), ln[:16]))
print(r)
