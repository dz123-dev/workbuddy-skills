# -*- coding: utf-8 -*-
"""RPM22BD + RPZF2 front view — appearance style (per official drawing + product photo), 2026-12-22.

Style: black line art on white; relay body grey-filled; model texts blue; terminal numbers bold black.
Geometry mm: socket 30x80 (RPZF2), relay 21x39 (RPM22BD) centred at x=15.
"""
import os, sys, math
sys.path.insert(0, r"C:/Users/20504/.workbuddy/skills/component-front-view/scripts")
import fvlib as L

TMP = r"C:/Users/20504/AppData/Local/Temp/q7/out/RPM22BD-RPZF2"
os.makedirs(TMP, exist_ok=True)
K = "#111111"
BLUE = "#1a35b5"
GREY = "#cbcbcb"
DARK = "#b2b2b2"

def P(x, y, r, a0, a1, n=14):
    return [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             y + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def T(s, x, y, fs, fill=K, anchor="start", layer="SILK", weight=400, font="LATIN"):
    return L.text(s, x, y, fs, fill=fill, weight=weight, anchor=anchor, font=font, layer=layer)

def LN(x1, y1, x2, y2, sw=0.28, layer="DETAIL", stroke=K):
    return L.line(x1, y1, x2, y2, stroke=stroke, sw=sw, layer=layer)

def screw(cx, cy, ro=1.95, layer="SCREW"):
    p = [L.circle(cx, cy, ro, stroke=K, sw=0.3, layer=layer),
         L.circle(cx, cy, ro * 0.68, stroke=K, sw=0.22, layer=layer)]
    a = ro * 0.66
    p.append(LN(cx - a, cy, cx + a, cy, sw=0.46, layer=layer))
    p.append(LN(cx, cy - a, cx, cy + a, sw=0.46, layer=layer))
    p.append(L.circle(cx, cy, 0.32, fill=K, stroke=K, sw=0.2, layer=layer))
    return p

def label(cx, cy, nema, iec):
    """printed terminal marking to the right of screw: small NEMA above, bold IEC below."""
    x = cx + 2.6
    return [T(nema, x, cy - 0.95, 1.05, fill=K, layer="SILK", weight=600),
            T(iec, x, cy + 1.0, 2.4, fill=K, layer="SILK", weight=700)]

def dash(x1, y1, x2, y2, n=5, sw=0.2):
    out = []
    for i in range(n):
        t0, t1 = i / n, i / n + 0.55 / n
        out.append(LN(x1 + (x2 - x1) * t0, y1 + (y2 - y1) * t0,
                      x1 + (x2 - x1) * t1, y1 + (y2 - y1) * t1, sw=sw, layer="CENTER"))
    return out

def device():
    p = []
    # ---------------- body outline 30x77.4 + neck notches (r2 @ y=40) + clip to y=80
    pts = [(0, 0), (30, 0), (30, 38)]
    pts += P(30, 40, 2.0, -90, -270, 18)[1:]
    pts += [(30, 77.4), (0, 77.4), (0, 42)]
    pts += P(0, 40, 2.0, 90, -90, 18)[1:]
    p.append(L.poly(pts, fill="#ffffff", stroke=K, sw=0.5, close=True, layer="OUTLINE"))

    # ---------------- ears / strips (top-left wide ear, bottom-right wide ear)
    p.append(LN(8.2, 0, 8.2, 20.5, sw=0.3, layer="DETAIL"))
    p.append(LN(8.2, 20.5, 0, 23.5, sw=0.3, layer="DETAIL"))
    p.append(LN(21.8, 57.0, 21.8, 77.4, sw=0.3, layer="DETAIL"))
    p.append(LN(21.8, 57.0, 30, 54.0, sw=0.3, layer="DETAIL"))

    # mounting slots 4.5 x 6 (center marks)
    for (sx, sy) in ((4.9, 5.9), (25.1, 71.2)):
        p.append(L.rect(sx - 1.75, sy - 3.0, 3.5, 6.0, stroke=K, sw=0.3, rx=1.75, layer="SLOT"))
        p += dash(sx - 3.0, sy, sx - 2.0, sy, n=1, sw=0.18)
        p += dash(sx + 2.0, sy, sx + 3.0, sy, n=1, sw=0.18)
        p += dash(sx, sy - 4.4, sx, sy + 4.4, n=6, sw=0.18)

    # ---------------- top terminal block
    p.append(L.rect(8.8, 2.0, 19.1, 15.8, stroke=K, sw=0.32, rx=0.6, layer="TERM"))
    p.append(LN(8.8, 11.3, 27.9, 11.3, sw=0.26, layer="TERM"))
    top_screws = [(14.3, 7.2, "44", "8"), (23.8, 7.2, "14", "5"),
                  (14.3, 15.6, "42", "4"), (23.8, 15.6, "12", "1")]
    for cx, cy, nm, iec in top_screws:
        p += screw(cx, cy)
        p += label(cx, cy, nm, iec)
    for tx in (12.3, 21.8):
        p.append(L.rect(tx, 10.75, 1.4, 1.1, stroke=K, sw=0.24, layer="TERM"))

    # ---------------- bottom terminal block (coil INPUT on top tier)
    p.append(L.rect(2.1, 59.3, 19.1, 15.3, stroke=K, sw=0.32, rx=0.6, layer="TERM"))
    p.append(LN(2.1, 66.2, 21.2, 66.2, sw=0.26, layer="TERM"))
    bot_screws = [(6.2, 61.7, "A2", "14"), (15.7, 61.7, "A1", "13"),
                  (6.2, 70.9, "41", "12"), (15.7, 70.9, "11", "9")]
    for cx, cy, nm, iec in bot_screws:
        p += screw(cx, cy)
        p += label(cx, cy, nm, iec)
    for tx in (4.2, 13.7):
        p.append(L.rect(tx, 65.65, 1.4, 1.1, stroke=K, sw=0.24, layer="TERM"))

    # tiny INPUT marks beside coil tier (like printed legend on socket)
    p.append(T("INPUT", 10.9, 64.75, 1.0, fill=K, anchor="middle", layer="SILK", weight=600))
    p.append(T("IEC \u25b2 / NEMA \u25bc", 2.2, 76.25, 1.0, fill=K, layer="SILK", weight=400))

    # socket model marking (blue, bottom centre)
    p.append(T("RPZF2", 15.6, 76.9, 1.9, fill=BLUE, anchor="middle", layer="SILK", weight=700))

    # ---------------- DIN release clip (bottom, protrudes to y=80)
    clip = [(10.4, 77.4), (11.3, 79.0), (12.6, 80.0), (17.4, 80.0), (18.7, 79.0), (19.6, 77.4)]
    p.append(L.poly(clip, fill="#ffffff", stroke=K, sw=0.34, close=True, layer="CLIP"))
    p.append(L.rect(13.5, 78.1, 3.0, 1.3, stroke=K, sw=0.24, rx=0.3, layer="CLIP"))

    # ---------------- RPM22BD relay 21 x 39 (x 4.5..25.5, y 19.6..58.6), grey body
    p.append(L.rect(4.5, 19.6, 21.0, 39.0, fill=GREY, stroke=K, sw=0.45, rx=1.4, layer="RELAY"))
    # top cap band
    p.append(L.rect(4.75, 19.85, 20.5, 1.55, fill=DARK, stroke=None, sw=0.2, rx=0.7, layer="RELAY_CAP"))
    p.append(LN(5.2, 21.45, 24.8, 21.45, sw=0.26, layer="RELAY"))
    # test button block + latch slider
    p.append(L.rect(5.9, 22.05, 7.4, 14.1, fill="#f3f3f3", stroke=K, sw=0.32, rx=0.9, layer="RELAY"))
    p.append(L.rect(8.3, 22.45, 2.7, 5.1, fill="#ffffff", stroke=K, sw=0.32, rx=0.75, layer="RELAY"))
    p.append(L.rect(9.2, 23.7, 0.9, 2.0, stroke=K, sw=0.26, rx=0.45, layer="RELAY"))
    # indicator window + "RPM"
    p.append(L.rect(16.9, 23.4, 6.5, 3.9, fill="#ffffff", stroke=K, sw=0.32, rx=0.5, layer="RELAY"))
    p.append(LN(17.5, 24.7, 22.8, 24.7, sw=0.22, layer="RELAY"))
    p.append(T("RPM", 20.15, 30.7, 2.1, fill=K, anchor="middle", layer="SILK", weight=600))
    # brand
    p.append(T("Schneider", 24.3, 41.3, 2.3, fill=K, anchor="end", layer="SILK", weight=700))
    p.append(T("Electric", 24.3, 43.6, 1.55, fill=K, anchor="end", layer="SILK", weight=600))
    # white label strip (model / rating, blue)
    p.append(L.rect(6.6, 46.6, 11.2, 6.4, fill="#ffffff", stroke=K, sw=0.32, rx=0.7, layer="RELAY"))
    p.append(T("RPM22BD", 7.35, 49.7, 2.15, fill=BLUE, layer="SILK", weight=700))
    p.append(T("24VDC  15A", 7.35, 52.3, 1.5, fill=BLUE, layer="SILK", weight=600))
    # LED lens (frame + rings)
    p.append(L.rect(19.6, 46.8, 4.9, 6.0, fill="#ffffff", stroke=K, sw=0.28, rx=0.8, layer="RELAY"))
    p.append(L.circle(22.05, 49.8, 2.05, stroke=K, sw=0.32, layer="LED"))
    p.append(L.circle(22.05, 49.8, 1.2, stroke=K, sw=0.28, layer="LED"))
    p.append(L.circle(22.05, 49.8, 0.42, fill=K, stroke=K, sw=0.2, layer="LED"))
    return p

META_RPM = dict(
    model="RPM22BD + RPZF2", W=30.0, H=80.0, w_label="30", h_label="80",
    chain=([0.0, 14.3, 23.8, 30.0], ["14.3", "9.5", "6.2"]),
    notes=[
        "外观：RPZF2 底座 30×80 + RPM22BD 继电器 21×39，组合深约 76 mm；单位 mm，1:1。",
        "端子（IEC）：上排 8/5、4/1；下排 14/13（线圈 INPUT）、12/9；小字为 NEMA 标记。",
        "线圈 13(−)/14(+)；9-1 常闭、9-5 常开；12-4 常闭、12-8 常开。",
        "外形 30/80、安装槽 4.5×6 取自官方尺寸图；端子区宽约 19，丝印按官方图测绘。",
        "黑白线稿：灰填充为继电器本体，蓝字为型号标识；开孔、接线以实物为准。",
    ],
    tb_rows=[
        ("型号", "RPZF2 + RPM22BD", 3.2, 700, "LATIN_B"),
        ("名称 / 品牌", "插拔式功率继电器 24VDC 15A + 2 C/O 底座 · Schneider", 2.05, 500, "CJK"),
        ("视图 / 比例", "正视图（按实物外观）  1:1", 2.2, 500, "CJK"),
        ("外形尺寸 W×H", "30×80 mm（底座）/ 21×39 mm（继电器）", 2.2, 600, "CJK"),
        ("数据来源", "Schneider RPZF2 数据表尺寸图 + RPM22BD 官方产品图；2026-12-22", 1.95, 400, "CJK"),
    ],
)

prims = device()
r = L.build_sheet(prims, META_RPM, TMP + "/RPM22BD-RPZF2.svg", TMP + "/RPM22BD-RPZF2.dxf", mono=True)
for ln in META_RPM["notes"]:
    print("note %.1f  %s" % (L.natural_width(ln, "CJK", 2.15 * 0.72), ln[:14]))
print(r)
