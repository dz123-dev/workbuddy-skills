# -*- coding: utf-8 -*-
"""Monochrome CAD symbol style (black line-art, circle-cross screws, serif model/rating in rounded box)
for NDR-120-48, LRD21C, RPM22BD+RPZF2. Overwrites the three front-view SVG/DXF outputs.
"""
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts")))
import fvlib as L

WS = r"C:/Users/20504/WorkBuddy/2026-12-18-18-18-41/output"
K = "#111111"

def scr(cx, cy, r, swc=0.62, layer="SCREW"):
    return [L.circle(cx, cy, r, stroke=K, sw=0.28, layer=layer),
            L.line(cx - r * 0.62, cy, cx + r * 0.62, cy, stroke=K, sw=swc, layer=layer),
            L.line(cx, cy - r * 0.62, cx, cy + r * 0.62, stroke=K, sw=swc, layer=layer)]

def T(s, x, y, fs, anchor="start", width=None, layer="SILK"):
    return L.text(s, x, y, fs, fill=K, weight=400, anchor=anchor, font="SERIF", width=width, layer=layer)

def R(x, y, w, h, sw=0.3, rx=0, layer="BODY"):
    return L.rect(x, y, w, h, stroke=K, sw=sw, rx=rx, layer=layer)

def LN(x1, y1, x2, y2, sw=0.28, layer="DETAIL"):
    return L.line(x1, y1, x2, y2, stroke=K, sw=sw, layer=layer)

# ============================================================ NDR-120-48 (40 x 125.2)
def ndr():
    p = [R(0, 0, 40, 125.2, sw=0.5, layer="OUTLINE")]
    # top terminal band
    p.append(LN(40, 17.4, 0, 17.4, sw=0.32))
    for cx in (7.2, 15.73, 24.27, 32.8):
        p += scr(cx, 8.6, 2.75)
    # main rounded "body" box with model + rating
    p.append(R(2.8, 20.6, 34.4, 48.4, sw=0.35, rx=3.2, layer="BODY"))
    p.append(T("NDR-120-48", 20.0, 29.4, 5.1, anchor="middle", width=29.5))
    p.append(T("120W", 5.2, 37.6, 4.6, width=12.5))
    p.append(T("48V 2.5A", 5.2, 44.6, 3.3, width=15.5))
    # small circles: DC OK led + ADJ pot (right column)
    p.append(T("DC OK", 32.6, 35.0, 1.9, anchor="middle", width=6.4))
    p.append(L.circle(32.6, 38.0, 1.45, stroke=K, sw=0.28, layer="LED"))
    p.append(L.circle(32.6, 38.0, 0.5, stroke=K, sw=0.28, layer="LED"))
    p.append(T("ADJ", 32.6, 43.6, 1.9, anchor="middle", width=3.6))
    p.append(L.circle(32.6, 47.4, 2.4, stroke=K, sw=0.28, layer="TRIM"))
    p.append(L.circle(32.6, 47.4, 1.1, stroke=K, sw=0.28, layer="TRIM"))
    # ventilation slots (outlined rounded slots, 2 columns x 5 rows)
    for r in range(5):
        y = 72.6 + r * 4.6
        for x in (4.8, 21.2):
            p.append(R(x, y, 14.0, 2.0, sw=0.26, rx=0.9, layer="VENT"))
    # bottom terminal band
    p.append(LN(0, 103.2, 40, 103.2, sw=0.32))
    for cx in (8.33, 20.0, 31.67):
        p += scr(cx, 109.9, 2.9)
    p.append(LN(0, 116.6, 40, 116.6, sw=0.32))
    for cx, lab in zip((8.33, 20.0, 31.67), ("FG", "N", "L")):
        p.append(T(lab, cx, 122.6, 2.9, anchor="middle"))
    return p

# ============================================================ LRD21C (45 x 66)
def lrd():
    p = [R(0, 0, 45, 66, sw=0.5, layer="OUTLINE")]
    # main rounded body box
    p.append(R(2.6, 2.8, 39.8, 37.8, sw=0.35, rx=3.2, layer="BODY"))
    p.append(T("LRD21C", 5.2, 12.6, 5.4, width=21.5))
    p.append(T("12-18A", 5.2, 21.2, 4.6, width=18.0))
    p.append(T("Class 10A", 5.2, 26.2, 2.5, width=11.5))
    # dial knob circle-cross (right-top)
    p += scr(34.6, 14.6, 4.4, swc=0.75, layer="DIAL")
    # reset / stop buttons as circles + cross
    p.append(T("RESET", 30.6, 26.4, 2.0, anchor="end", width=6.4))
    p += scr(34.6, 25.6, 2.3, swc=0.55, layer="BUTTON")
    p.append(T("STOP", 30.6, 33.8, 2.0, anchor="end", width=4.6))
    p += scr(34.6, 33.0, 2.6, swc=0.6, layer="BUTTON")
    # auxiliary terminal band 97 98 95 96
    p.append(LN(0, 42.2, 45, 42.2, sw=0.32))
    for cx in (7.35, 16.95, 26.55, 36.15):
        p += scr(cx, 47.4, 2.4)
    p.append(LN(0, 54.0, 45, 54.0, sw=0.32))
    for cx, lab in zip((7.35, 16.95, 26.55, 36.15), ("97", "98", "95", "96")):
        p.append(T(lab, cx, 53.2, 2.1, anchor="middle"))
    # power terminal band T1 T2 T3
    for cx in (7.5, 22.5, 37.5):
        p += scr(cx, 59.8, 2.85)
    for cx, lab in zip((7.5, 22.5, 37.5), ("T1", "T2", "T3")):
        p.append(T(lab, cx, 65.3, 2.2, anchor="middle"))
    return p

# ============================================================ RPM22BD + RPZF2 (30 x 80)
def rpm():
    p = [R(0, 0, 30, 80, sw=0.5, layer="OUTLINE")]
    # top terminal band 2 x 2
    p.append(LN(0, 19.6, 30, 19.6, sw=0.32))
    for cx in (5.5, 24.5):
        for cy in (6.4, 14.2):
            p += scr(cx, cy, 2.35)
    # relay body rounded box
    p.append(R(2.6, 21.4, 24.8, 36.8, sw=0.35, rx=3.0, layer="BODY"))
    p.append(T("RPM22BD", 4.6, 29.6, 4.4, width=16.0))
    p.append(T("24VDC", 4.6, 35.8, 3.2, width=11.0))
    p.append(T("15A", 4.6, 49.4, 4.4, width=7.2))
    # test button circle-cross + LED small circle
    p += scr(21.2, 47.4, 3.0, swc=0.65, layer="BUTTON")
    p.append(L.circle(15.2, 47.4, 1.35, stroke=K, sw=0.28, layer="LED"))
    p.append(L.circle(15.2, 47.4, 0.45, stroke=K, sw=0.28, layer="LED"))
    # bottom terminal band 2 x 2
    p.append(LN(0, 59.6, 30, 59.6, sw=0.32))
    for cx in (5.5, 24.5):
        for cy in (65.0, 73.0):
            p += scr(cx, cy, 2.35)
    # DIN release clip outline
    p.append(R(11.0, 77.2, 8.0, 2.4, sw=0.3, rx=0.5, layer="CLIP"))
    return p

# ============================================================ metas + build
META_NDR = dict(
    model="NDR-120-48", W=40.0, H=125.2, w_label="40", h_label="125.2",
    chain=([7.2, 15.73, 24.27, 32.8], ["8.53", "8.54", "8.53"]),
    notes=[
        "外形 40×125.2×113.5 mm（W×H×D），MEAN WELL NDR-120 官方数据手册机械规格；单位 mm，1:1。",
        "黑白符号风格：轮廓/螺钉/端子/铭牌框线稿，与 LC1D 系列电气符号一致，便于平面布局叠加。",
        "垂直安装：输入端子朝下、输出朝上；DIN 导轨 TS35/7.5 或 TS35/15。",
        "间隙：左右各 ≥5、上方 ≥40、下方 ≥20；端子 TB2 上：1、2=-V，3、4=+V；TB1 下：1=FG，2=N，3=L。",
        "DC OK 绿灯、ADJ 微调 48–55 V；端子中心距 8.53 为按面板比例推算，以实物为准。",
    ],
    tb_rows=[
        ("型号", "NDR-120-48", 3.2, 700, "LATIN_B"),
        ("名称 / 品牌", "导轨式开关电源 120W 48V 2.5A · MEAN WELL（明纬）", 2.2, 500, "CJK"),
        ("视图 / 比例", "正视图（黑白符号）  1:1", 2.2, 500, "CJK"),
        ("外形尺寸 W×H×D", "40 × 125.2 × 113.5 mm", 2.5, 600, "LATIN_B"),
        ("数据来源", "MEAN WELL NDR-120 官方数据手册 + 官方产品图；2026-12-21", 2.0, 400, "CJK"),
    ],
)
META_LRD = dict(
    model="LRD21C", W=45.0, H=66.0, w_label="45", h_label="66",
    chain=([7.35, 16.95, 26.55, 36.15], ["9.6", "9.6", "9.6"]),
    notes=[
        "外形 45×66×70 mm（W×H×D），Schneider Electric 官方 LRD21C 产品数据；单位 mm，1:1。",
        "黑白符号风格：圆角铭牌框内标注 LRD21C / 12-18A / Class 10A，螺钉与按钮均用圆圈十字符号。",
        "整定 12–18 A，脱扣等级 10A；辅助触点 97-98 NO、95-96 NC；主回路端子 T1/T2/T3。",
        "可直接插装于 LC1D18…D38 接触器下方，或加 LAD7B106 转接件后 DIN 导轨/底板安装。",
        "辅助端子中心距 9.6 为按官方渲染图测绘（推算）；按钮、刻度位置为示意，以实物为准。",
    ],
    tb_rows=[
        ("型号", "LRD21C", 3.2, 700, "LATIN_B"),
        ("名称 / 品牌", "TeSys Deca 热过载继电器 12–18A · Schneider Electric", 2.15, 500, "CJK"),
        ("视图 / 比例", "正视图（黑白符号）  1:1", 2.2, 500, "CJK"),
        ("外形尺寸 W×H×D", "45 × 66 × 70 mm", 2.5, 600, "LATIN_B"),
        ("数据来源", "Schneider Electric LRD21C 产品数据表（45/66/70 mm）+ 官方渲染图；2026-12-21", 2.0, 400, "CJK"),
    ],
)
META_RPM = dict(
    model="RPM22BD + RPZF2", W=30.0, H=80.0, w_label="30", h_label="80",
    chain=([5.5, 24.5], ["19"]),
    notes=[
        "组合外形：插座 30×80 mm（W×H），继电器前面板 21×39 mm，组合深度约 76 mm；单位 mm，1:1。",
        "黑白符号风格：插座轮廓 + 上下 2×2 圆圈十字端子 + 圆角铭牌框（RPM22BD / 24VDC / 15A）。",
        "RPZF2：2 C/O 底座 16 A / <250 V，M3.5 螺钉压接，35 mm DIN 导轨/面板安装。",
        "RPM22BD：2 C/O 功率继电器 15 A，线圈 24 V DC，带可锁定测试按钮与 LED（符号中为圆圈十字与小圆）。",
        "上排端子列距 19 为官方尺寸图值；端子行为符号化示意，装配开孔以实物与官方尺寸图为准。",
    ],
    tb_rows=[
        ("型号", "RPM22BD + RPZF2", 3.2, 700, "LATIN_B"),
        ("名称 / 品牌", "插拔式功率继电器 24VDC 15A + 2 C/O 底座 · Schneider Electric", 2.1, 500, "CJK"),
        ("视图 / 比例", "正视图（黑白符号）  1:1", 2.2, 500, "CJK"),
        ("外形尺寸 W×H", "30×80 mm（插座）/ 21×39 mm（继电器）", 2.2, 600, "CJK"),
        ("数据来源", "Schneider RPZF2 数据表尺寸图 + RPM22BD 产品数据 + 官方产品图；2026-12-21", 1.95, 400, "CJK"),
    ],
)

BUILD = [("NDR-120-48", ndr, META_NDR), ("LRD21C", lrd, META_LRD), ("RPM22BD-RPZF2", rpm, META_RPM)]

if __name__ == "__main__":
    for folder, fn, meta in BUILD:
        out = os.path.join(WS, folder)
        prims = fn()
        base = "NDR-120-48" if folder == "NDR-120-48" else ("LRD21C" if folder == "LRD21C" else "RPM22BD-RPZF2")
        r = L.build_sheet(prims, meta, os.path.join(out, base + "_front-view.svg"), os.path.join(out, base + "_front-view.dxf"), mono=True)
        print(folder, r, "prims", len(prims))
