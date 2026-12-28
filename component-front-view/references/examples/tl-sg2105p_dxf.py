# -*- coding: utf-8 -*-
"""TL-SG2105P front-view -> DXF (R2013, mm, 1:1) with layers, RJ45 block, real DIMENSION entities.
Sheet 150x86 mm; DXF origin = sheet bottom-left, Y up. Panel top-left = (24,69), panel 100x25 mm.
Run: python gen_dxf_sg2105p.py
"""
import os, math
import ezdxf
from ezdxf.enums import TextEntityAlignment
from PIL import ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "TL-SG2105P_front-view.dxf")
SHEET_W, SHEET_H = 150.0, 86.0
PX0, PY0 = 24.0, 69.0

FRAME = dict(x0=6.2, x1=66.5, y0=4.8, y1=18.4)
CX = [14.2, 28.95, 43.7, 58.45]
STEP_HW = [3.72, 4.42, 6.42]
STEP_Y = [6.62, 8.10]
CAV_BOT = 16.7
PIN_OFFS = [-2.46 + i * 1.025 for i in range(8)]

def P(x, y):
    return (PX0 + x, PY0 - y)

def S(x, y):
    return (x, SHEET_H - y)

doc = ezdxf.new("R2013")
doc.units = ezdxf.units.MM
doc.header["$INSUNITS"] = 4
doc.header["$MEASUREMENT"] = 1
doc.header["$LUNITS"] = 2
msp = doc.modelspace()

LAYER_DEFS = [
    ("OUTLINE",        7,  (22, 22, 24),     30),
    ("DETAIL",         8,  (130, 130, 134),  13),
    ("SILK",           7,  (241, 241, 240),  18),
    ("SILK_EMBOSS",    8,  (70, 70, 74),     13),
    ("RJ45_OUTLINE",   7,  (0, 0, 0),        25),
    ("RJ45_DETAIL",    8,  (100, 100, 106),  13),
    ("RJ45_MARK",      7,  (234, 234, 231),  13),
    ("PINS",           40, (193, 154, 55),   50),
    ("PINS_HL",        40, (236, 209, 124),  13),
    ("LED_RIM",        3,  (30, 110, 54),    18),
    ("LED",            3,  (65, 199, 104),   18),
    ("LED_CORE",       3,  (201, 248, 214),  18),
    ("SFP_OUTLINE",    7,  (0, 0, 0),        25),
    ("SFP_DETAIL",     8,  (112, 112, 118),  13),
    ("SFP_HL",         8,  (78, 78, 82),     13),
    ("DIM",            5,  (31, 95, 176),    18),
    ("TITLE",          7,  (60, 64, 70),     25),
    ("TITLE_TEXT",     7,  (29, 29, 31),     13),
    ("TITLE_LABEL",    8,  (112, 118, 126),  13),
    ("NOTES",          8,  (74, 79, 87),     13),
    ("SHEET_BORDER",   9,  (200, 204, 210),  13),
    ("HATCH_PANEL",    8,  (44, 44, 46),      0),
    ("HATCH_METAL",    7,  (217, 217, 214),   0),
    ("HATCH_PORT",     7,  (21, 21, 22),      0),
    ("HATCH_BLACK",    7,  (6, 6, 7),         0),
    ("HATCH_CAVITY",   7,  (15, 15, 16),      0),
    ("HATCH_DETAIL",   8,  (44, 44, 46),      0),
    ("HATCH_PINBED",   7,  (8, 8, 10),        0),
    ("HATCH_LIP",      8,  (27, 27, 29),      0),
    ("HATCH_WHITE",    7,  (234, 234, 231),   0),
    ("HATCH_PUREW",    7,  (255, 255, 255),   0),
    ("HATCH_SFP",      7,  (36, 36, 38),      0),
    ("HATCH_SFP_COVER",8,  (56, 56, 59),      0),
    ("HATCH_SFP_INNER",8,  (49, 49, 52),      0),
    ("HATCH_SFP_FACET",8,  (48, 48, 51),      0),
    ("HATCH_DARKFILL", 8,  (13, 13, 14),      0),
]
RGB = {}
for name, aci, col, lw in LAYER_DEFS:
    lay = doc.layers.add(name, color=aci)
    lay.rgb = col
    lay.dxf.lineweight = lw
    RGB[name] = col

for name, font in [("LATIN", "arial.ttf"), ("LATIN_B", "arialbd.ttf"),
                   ("LATIN_BLK", "ariblk.ttf"), ("CJK", "simhei.ttf")]:
    st = doc.styles.new(name, dxfattribs={"font": font})
    st.dxf.width = 1.0

FONT_DIR = r"C:\Windows\Fonts"
FONT_FILES = {"LATIN": "arial.ttf", "LATIN_B": "arialbd.ttf",
              "LATIN_BLK": "ariblk.ttf", "CJK": "simhei.ttf"}
_fonts = {}

def natural_width(s, style, em_mm):
    fn = os.path.join(FONT_DIR, FONT_FILES[style])
    try:
        if fn not in _fonts:
            _fonts[fn] = ImageFont.truetype(fn, 200)
        return _fonts[fn].getlength(s) / 200.0 * em_mm
    except Exception:
        return None

def add_text(layout, s, p, h, layer, style="LATIN", target=None, align="left", em_ratio=None, fit_only=False):
    """target = desired/max width (mm). em_ratio 0.72: DXF height treated as cap height (renderer-robust)."""
    wf = 1.0
    if target:
        em_ratio = em_ratio or 0.72
        nat = natural_width(s, style, h / em_ratio)
        if nat and nat > 0:
            ratio = target / nat
            # fit_only: keep 10% safety margin (renderer/AutoCAD font metric differences)
            wf = max(0.55, min(1.0, ratio * 0.90)) if fit_only else max(0.55, min(1.6, ratio))
    t = layout.add_text(s, height=h, dxfattribs={"layer": layer, "style": style, "width": wf})
    al = {"left": TextEntityAlignment.LEFT, "center": TextEntityAlignment.CENTER,
          "right": TextEntityAlignment.RIGHT}[align]
    t.set_placement(p, align=al)
    return t

def add_hatch(points, layer):
    h = msp.add_hatch(color=256, dxfattribs={"layer": layer})
    h.rgb = RGB[layer]
    h.paths.add_polyline_path(points, is_closed=True)
    return h

def hatch_rect_panel(x0, y0, x1, y1, layer):
    return add_hatch([P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)], layer)

def add_rounded_rect(layout, x0, y0, x1, y1, r, layer, lw=None):
    t = math.tan(math.radians(90.0) / 4.0)
    verts = [(x0 + r, y0, 0), (x1 - r, y0, t), (x1, y0 + r, 0), (x1, y1 - r, t),
             (x1 - r, y1, 0), (x0 + r, y1, t), (x0, y1 - r, 0), (x0, y0 + r, t)]
    attrs = {"layer": layer}
    if lw:
        attrs["lineweight"] = lw
    return layout.add_lwpolyline(verts, format="xyb", close=True, dxfattribs=attrs)

def add_poly(layout, pts, layer, close=True):
    return layout.add_lwpolyline(pts, close=close, dxfattribs={"layer": layer})

def add_line(layout, p1, p2, layer):
    return layout.add_line(p1, p2, dxfattribs={"layer": layer})

# ================================================================ 1) hatches (draw first, under linework)
hatch_rect_panel(0, 0, 100, 25, "HATCH_PANEL")
hatch_rect_panel(FRAME["x0"], FRAME["y0"], FRAME["x1"], FRAME["y1"], "HATCH_METAL")

def pocket_poly(cx):
    a, b, c = STEP_HW
    y0, y1, y2, yb = FRAME["y0"], STEP_Y[0], STEP_Y[1], CAV_BOT
    return [(cx - a, y0), (cx + a, y0), (cx + a, y1), (cx + b, y1), (cx + b, y2),
            (cx + c, y2), (cx + c, yb), (cx - c, yb), (cx - c, y2), (cx - b, y2),
            (cx - b, y1), (cx - a, y1)]

for cx in CX:
    add_hatch([P(x, y) for x, y in pocket_poly(cx)], "HATCH_PORT")
    hatch_rect_panel(cx - 3.3, 4.98, cx + 3.3, 6.44, "HATCH_BLACK")
    hatch_rect_panel(cx - 6.14, 8.15, cx + 6.14, 16.15, "HATCH_CAVITY")
    hatch_rect_panel(cx - 2.55, 7.2, cx - 1.63, 10.75, "HATCH_DETAIL")
    hatch_rect_panel(cx - 3.15, 10.72, cx + 5.2, 15.77, "HATCH_PINBED")
    hatch_rect_panel(cx - 5.92, 15.42, cx + 5.92, 15.92, "HATCH_LIP")
    hatch_rect_panel(cx - 6.03, 10.28, cx - 5.05, 12.66, "HATCH_WHITE")
    hatch_rect_panel(cx - 6.03, 10.28, cx - 5.05, 10.62, "HATCH_PUREW")

hatch_rect_panel(72.05, 7.15, 87.35, 18.7, "HATCH_SFP")
for i in range(6):
    hatch_rect_panel(73.55 + i * 2.25, 7.47, 73.55 + i * 2.25 + 1.25, 8.09, "HATCH_DARKFILL")
for i in range(4):
    hatch_rect_panel(86.4, 8.65 + i * 2.25, 87.02, 8.65 + i * 2.25 + 1.25, "HATCH_DARKFILL")
hatch_rect_panel(75.15, 11.55, 84.85, 17.35, "HATCH_SFP_COVER")
hatch_rect_panel(75.9, 12.25, 83.45, 16.65, "HATCH_SFP_INNER")
add_hatch([P(83.4, 11.75), P(84.6, 12.9), P(84.6, 16.9), P(83.4, 16.9)], "HATCH_SFP_FACET")
add_hatch([P(90.15, 10.6), P(91.05, 9.72), P(91.05, 11.48)], "HATCH_PUREW")

# ================================================================ 2) RJ45 block (base point = port centre x, panel top line)
blk = doc.blocks.new("RJ45_PORT", base_point=(0, 0))

def B(x, y):
    return (x, -y)

def bpoly(pts, layer):
    return blk.add_lwpolyline([B(x, y) for x, y in pts], close=True, dxfattribs={"layer": layer})

def bline(p1, p2, layer):
    return blk.add_line(B(*p1), B(*p2), dxfattribs={"layer": layer})

a, b, c = STEP_HW
y0, y1, y2, yb = FRAME["y0"], STEP_Y[0], STEP_Y[1], CAV_BOT
bpoly([(-a, y0), (a, y0), (a, y1), (b, y1), (b, y2), (c, y2), (c, yb),
       (-c, yb), (-c, y2), (-b, y2), (-b, y1), (-a, y1)], "RJ45_OUTLINE")
bpoly([(-3.3, 4.98), (3.3, 4.98), (3.3, 6.44), (-3.3, 6.44)], "RJ45_DETAIL")
for p1, p2 in [((-4.42, y1), (-3.72, y1)), ((3.72, y1), (4.42, y1)),
               ((-6.42, y2), (-4.42, y2)), ((4.42, y2), (6.42, y2))]:
    bline(p1, p2, "RJ45_DETAIL")
bpoly([(-6.14, 8.15), (6.14, 8.15), (6.14, 16.15), (-6.14, 16.15)], "RJ45_DETAIL")
bpoly([(-2.55, 7.2), (-1.63, 7.2), (-1.63, 10.75), (-2.55, 10.75)], "RJ45_DETAIL")
t = add_text(blk, "TP-LINK", B(1.15, 10.38), 0.65, "SILK_EMBOSS", "LATIN_B", align="center")
bpoly([(-3.15, 10.72), (5.2, 10.72), (5.2, 15.77), (-3.15, 15.77)], "RJ45_DETAIL")
for off in PIN_OFFS:
    bline((off + 0.98, 10.25), (off, 15.06), "PINS")
    bline((off + 0.83, 10.3), (off - 0.15, 15.02), "PINS_HL")
bpoly([(-5.92, 15.42), (5.92, 15.42), (5.92, 15.92), (-5.92, 15.92)], "RJ45_DETAIL")
bpoly([(-6.03, 10.28), (-5.05, 10.28), (-5.05, 12.66), (-6.03, 12.66)], "RJ45_MARK")
bpoly([(-6.03, 10.28), (-5.05, 10.28), (-5.05, 10.62), (-6.03, 10.62)], "RJ45_MARK")
lc = B(-5.62, 7.02)
for r, lay in [(0.7, "LED_RIM"), (0.546, "LED"), (0.28, "LED_CORE")]:
    blk.add_circle(lc, r, dxfattribs={"layer": lay})

for cx in CX:
    msp.add_blockref("RJ45_PORT", P(cx, 0), dxfattribs={"layer": "0"})

# ================================================================ 3) panel linework
add_rounded_rect(msp, PX0, PY0 - 25, PX0 + 100, PY0, 0.6, "OUTLINE")
add_line(msp, P(0.75, 0.53), P(99.25, 0.53), "DETAIL")
add_line(msp, P(0.5, 24.65), P(99.5, 24.65), "DETAIL")
add_line(msp, P(70.5, 0.9), P(70.5, 24.1), "DETAIL")
add_line(msp, P(89.0, 0.9), P(89.0, 24.1), "DETAIL")

# silver metal frame + bevel highlights
def rrect_panel(x0, y0, x1, y1, r, layer):
    return add_rounded_rect(msp, PX0 + x0, PY0 - y1, PX0 + x1, PY0 - y0, r, layer)

rrect_panel(FRAME["x0"], FRAME["y0"], FRAME["x1"], FRAME["y1"], 0.28, "OUTLINE")
add_line(msp, P(6.55, 5.02), P(66.15, 5.02), "RJ45_MARK")
add_line(msp, P(6.55, 18.18), P(66.15, 18.18), "DETAIL")

# SFP recess / dust cover / EMI fingers
rrect_panel(72.05, 7.15, 87.35, 18.7, 0.22, "SFP_OUTLINE")
rrect_panel(72.35, 7.45, 87.05, 18.4, 0.16, "SFP_DETAIL")
for i in range(6):
    x = 73.55 + i * 2.25
    add_poly(msp, [P(x, 7.47), P(x + 1.25, 7.47), P(x + 1.25, 8.09), P(x, 8.09)], "SFP_DETAIL")
for i in range(4):
    y = 8.65 + i * 2.25
    add_poly(msp, [P(86.4, y), P(87.02, y), P(87.02, y + 1.25), P(86.4, y + 1.25)], "SFP_DETAIL")
rrect_panel(75.15, 11.55, 84.85, 17.35, 0.38, "SFP_OUTLINE")
rrect_panel(75.9, 12.25, 83.45, 16.65, 0.26, "SFP_DETAIL")
add_line(msp, P(76.1, 12.47), P(80.85, 12.47), "SFP_HL")
add_poly(msp, [P(83.4, 11.75), P(84.6, 12.9), P(84.6, 16.9), P(83.4, 16.9)], "SFP_OUTLINE")
add_line(msp, P(83.4, 11.9), P(84.5, 13.0), "SFP_HL")
add_line(msp, P(72.25, 7.21), P(87.15, 7.21), "SFP_HL")

# status LEDs + white pointer triangle
for (lx, ly) in [(93.62, 10.2), (93.63, 15.97)]:
    for r, lay in [(0.86, "LED_RIM"), (0.671, "LED"), (0.344, "LED_CORE")]:
        msp.add_circle(P(lx, ly), r, dxfattribs={"layer": lay})
add_poly(msp, [P(90.15, 10.6), P(91.05, 9.72), P(91.05, 11.48)], "SILK")

# silkscreen
add_poly(msp, [P(13.76, 21.15), P(13.76, 22.95), P(32.35, 22.95)], "SILK", close=False)
add_poly(msp, [P(38.45, 22.95), P(57.44, 22.95), P(57.44, 21.15)], "SILK", close=False)
add_text(msp, "TP-LINK", P(6.32, 4.66), 2.88, "SILK", "LATIN_BLK", target=20.6)
add_text(msp, "Web Managed PoE Switch", P(29.9, 4.42), 1.62, "SILK", "LATIN", target=23.5)
add_text(msp, "TL-SG2105P", P(83.6, 4.02), 1.87, "SILK", "LATIN_B", target=14.3)
for n, tx in zip("1234", [13.35, 28.1, 42.6, 57.0]):
    add_text(msp, n, P(tx, 20.98), 1.8, "SILK", "LATIN_B", align="center")
add_text(msp, "PoE", P(35.4, 23.62), 1.66, "SILK", "LATIN_B", target=4.5, align="center")
add_text(msp, "5(Uplink)", P(79.57, 22.0), 1.76, "SILK", "LATIN", target=9.7, align="center")
add_text(msp, "Link/Act", P(93.8, 7.98), 1.66, "SILK", "LATIN_B", target=7.3, align="center")
add_text(msp, "Power", P(93.6, 19.55), 1.69, "SILK", "LATIN_B", target=5.7, align="center")

# ================================================================ 4) sheet border, notes, title block
add_poly(msp, [(3.5, 3.5), (146.5, 3.5), (146.5, 82.5), (3.5, 82.5)], "SHEET_BORDER")

add_text(msp, "注：单位 mm。外形 100×98×25（W×D×H，TP-LINK 官网规格参数）。端口中心线距顶边 12.5（机身高度居中）。",
         S(24, 57.7), 1.85, "NOTES", "CJK", target=120.0, fit_only=True)
add_text(msp, "端口间距及定位尺寸按官方产品图比例测算（标称 14.75 间距）；机柜开孔、导轨/挂装定位请以实物或官方外形图复核。",
         S(24, 61.1), 1.85, "NOTES", "CJK", target=120.0, fit_only=True)

# title block: x 24..124, y(dxf) 4.5..21 ; row divider y=13
add_poly(msp, [(24, 4.5), (124, 4.5), (124, 21), (24, 21)], "TITLE")
add_line(msp, (24, 13), (124, 13), "TITLE")
for x in (50, 78, 100, 110):
    add_line(msp, (x, 13), (x, 21), "TITLE")
for x in (50, 76):
    add_line(msp, (x, 4.5), (x, 13), "TITLE")

for lab, x in [("型号", 25.4), ("名称", 51.4), ("视图", 79.4), ("比例", 101.4), ("日期", 111.4)]:
    add_text(msp, lab, S(x, 67.8), 1.59, "TITLE_LABEL", "CJK")
for s, x, h, style, mw in [("TL-SG2105P", 25.4, 2.09, "LATIN_B", 23.6),
                            ("全千兆云管理PoE交换机", 51.4, 1.94, "CJK", 25.6),
                            ("正视图（前面板）", 79.4, 1.76, "CJK", 19.6),
                            ("1:1", 101.4, 1.8, "LATIN_B", 7.6),
                            ("2026-12-18", 111.4, 1.48, "LATIN", 11.6)]:
    add_text(msp, s, S(x, 71.45), h, "TITLE_TEXT", style, target=mw, fit_only=True)

for lab, x in [("外形尺寸（W×D×H）", 25.4), ("端口中心线", 51.4), ("数据来源", 77.4)]:
    add_text(msp, lab, S(x, 75.8), 1.59, "TITLE_LABEL", "CJK")
for s, x, h, style, mw in [("100×98×25 mm", 25.4, 1.8, "LATIN_B", 23.6),
                            ("距顶边 12.5 mm", 51.4, 1.98, "CJK", 23.6),
                            ("TP-LINK 官网规格参数 + 官方产品图测算", 77.4, 1.85, "CJK", 45.0)]:
    add_text(msp, s, S(x, 79.4), h, "TITLE_TEXT", style, target=mw, fit_only=True)

# ================================================================ 5) real DIMENSION entities (mm, 1:1)
doc.dimstyles.new("E-STD", dxfattribs={
    "dimtxt": 2.2, "dimasz": 1.4, "dimexo": 1.0, "dimexe": 1.2, "dimgap": 0.6,
    "dimtad": 1, "dimdec": 2, "dimtxsty": "LATIN", "dimlfac": 1.0, "dimscale": 1.0,
    "dimclrd": 256, "dimclre": 256, "dimclrt": 256, "dimtih": 0, "dimtoh": 0,
})

dims = []
dims.append(msp.add_linear_dim(base=(74.0, 75.8), p1=(24.0, 69.0), p2=(124.0, 69.0),
                               angle=0, text="100", dimstyle="E-STD", dxfattribs={"layer": "DIM"}))
dims.append(msp.add_linear_dim(base=(134.5, 56.5), p1=(124.0, 44.0), p2=(124.0, 69.0),
                               angle=90, text="25", dimstyle="E-STD", dxfattribs={"layer": "DIM"}))
xs = [24.0 + p for p in (0.0, 14.2, 28.95, 43.7, 58.45, 79.7, 100.0)]
for i, label in enumerate(["14.2", "14.75", "14.75", "14.75", "21.25", "20.3"]):
    x1, x2 = xs[i], xs[i + 1]
    dims.append(msp.add_linear_dim(base=((x1 + x2) / 2.0, 36.4), p1=(x1, 44.0), p2=(x2, 44.0),
                                   angle=0, text=label, dimstyle="E-STD", dxfattribs={"layer": "DIM"}))
for d in dims:
    d.render()

# ================================================================ 6) save
doc.header["$EXTMIN"] = (0.0, 0.0, 0.0)
doc.header["$EXTMAX"] = (150.0, 86.0, 0.0)
doc.set_modelspace_vport(height=98, center=(75.0, 43.0))
auditor = doc.audit()
doc.saveas(OUT)
print("written:", OUT)
print("audit errors:", len(auditor.errors), "fixes:", len(auditor.fixes))
print("entities in modelspace:", len(msp), "| layers:", len(doc.layers), "| dims:", len(dims))
