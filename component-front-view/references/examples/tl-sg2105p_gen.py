# -*- coding: utf-8 -*-
"""Generate TL-SG2105P (commercial, 100x98x25mm) front view: SVG sheet, HTML viewer, inline widget SVG."""
import os, json, html

OUT = r"C:/Users/20504/WorkBuddy/2026-12-18-18-18-41/output/TL-SG2105P"
os.makedirs(OUT, exist_ok=True)

# ---------------- measured geometry (mm), origin = panel top-left, x right, y down ----------------
W, H = 100.0, 25.0
FRAME = dict(x0=6.2, x1=66.5, y0=4.8, y1=18.4)
CX = [14.2, 28.95, 43.7, 58.45]          # RJ45 port centres
SFP_CX = 79.7
SFP = dict(x0=72.05, x1=87.35, y0=7.15, y1=18.7)
STEP_HW = [3.72, 4.42, 6.42]             # arch half widths: top latch / mid step / main cavity
STEP_Y = [6.62, 8.10]                    # y where arch widens
CAV_BOT = 16.7
LED_PORTS = [(cx - 5.62, 7.02) for cx in CX]
PIN_OFFS = [-2.46 + i * 1.025 for i in range(8)]

SILK = "#f1f1f0"
DIM = "#1f5fb0"
INK = "#1d1d1f"

def pocket_path(cx):
    a, b, c = STEP_HW
    y1, y2 = STEP_Y
    y0 = FRAME["y0"]
    yb = CAV_BOT
    r = 0.22
    return (f"M{cx-a:.2f},{y0:.2f} L{cx+a:.2f},{y0:.2f} L{cx+a:.2f},{y1:.2f} "
            f"L{cx+b:.2f},{y1:.2f} L{cx+b:.2f},{y2:.2f} L{cx+c:.2f},{y2:.2f} "
            f"L{cx+c:.2f},{yb-r:.2f} Q{cx+c:.2f},{yb:.2f} {cx+c-r:.2f},{yb:.2f} "
            f"L{cx-c+r:.2f},{yb:.2f} Q{cx-c:.2f},{yb:.2f} {cx-c:.2f},{yb-r:.2f} "
            f"L{cx-c:.2f},{y2:.2f} L{cx-b:.2f},{y2:.2f} L{cx-b:.2f},{y1:.2f} "
            f"L{cx-a:.2f},{y1:.2f} Z")

def port_group(cx):
    a, b, c = STEP_HW
    y1, y2 = STEP_Y
    g = []
    g.append(f'<path d="{pocket_path(cx)}" fill="#151516" stroke="#000" stroke-width="0.12"/>')
    # inner latch chamber (upper)
    g.append(f'<rect x="{cx-a+0.42:.2f}" y="{FRAME["y0"]+0.18:.2f}" width="{2*a-0.84:.2f}" height="{y1-FRAME["y0"]-0.62:.2f}" rx="0.2" fill="#060607" stroke="#242426" stroke-width="0.1"/>')
    # step ledges catching light
    g.append(f'<line x1="{cx-b:.2f}" y1="{y1:.2f}" x2="{cx-a:.2f}" y2="{y1:.2f}" stroke="#3a3a3d" stroke-width="0.16"/>')
    g.append(f'<line x1="{cx+a:.2f}" y1="{y1:.2f}" x2="{cx+b:.2f}" y2="{y1:.2f}" stroke="#3a3a3d" stroke-width="0.16"/>')
    g.append(f'<line x1="{cx-c:.2f}" y1="{y2:.2f}" x2="{cx-b:.2f}" y2="{y2:.2f}" stroke="#343437" stroke-width="0.16"/>')
    g.append(f'<line x1="{cx+b:.2f}" y1="{y2:.2f}" x2="{cx+c:.2f}" y2="{y2:.2f}" stroke="#343437" stroke-width="0.16"/>')
    # main cavity
    g.append(f'<rect x="{cx-c+0.28:.2f}" y="{y2+0.05:.2f}" width="{2*c-0.56:.2f}" height="{CAV_BOT-y2-0.55:.2f}" rx="0.28" fill="#0f0f10" stroke="#28282a" stroke-width="0.14"/>')
    # latch guide rib (left of centre)
    g.append(f'<rect x="{cx-2.55:.2f}" y="{y2-0.9:.2f}" width="0.92" height="3.55" rx="0.15" fill="#2c2c2e" stroke="#1a1a1c" stroke-width="0.08"/>')
    # embossed brand on the jack face
    g.append(f'<text x="{cx+1.15:.2f}" y="10.38" font-family="Arial, Helvetica, sans-serif" font-size="0.9" font-weight="700" letter-spacing="0.06" text-anchor="middle" fill="#3d3d40">TP-LINK</text>')
    # connector field (dark pin bed)
    g.append(f'<rect x="{cx-3.15:.2f}" y="10.72" width="8.35" height="5.05" rx="0.18" fill="#08080a"/>')
    # 8 gold contacts, leaning (top to the right)
    for off in PIN_OFFS:
        xt = cx + off + 0.98
        xb = cx + off
        g.append(f'<line x1="{xt:.2f}" y1="10.25" x2="{xb:.2f}" y2="15.06" stroke="#c19a37" stroke-width="0.56" stroke-linecap="butt"/>')
        g.append(f'<line x1="{xt-0.15:.2f}" y1="10.3" x2="{xb-0.15:.2f}" y2="15.02" stroke="#ecd17c" stroke-width="0.16" stroke-linecap="butt"/>')
    # bottom lip / comb
    g.append(f'<rect x="{cx-c+0.5:.2f}" y="15.42" width="{2*c-1.0:.2f}" height="0.5" rx="0.12" fill="#1b1b1d"/>')
    # white latch-spring mark at left wall
    g.append(f'<rect x="{cx-6.03:.2f}" y="10.28" width="0.98" height="2.38" rx="0.14" fill="#eaeae7"/>')
    g.append(f'<rect x="{cx-6.03:.2f}" y="10.28" width="0.98" height="0.34" rx="0.1" fill="#ffffff"/>')
    return "".join(g)

def led(cx, cy, r=0.72):
    return (f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="#1e6e36"/>'
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r*0.78:.2f}" fill="#41c768"/>'
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r*0.40:.2f}" fill="#c9f8d6"/>')

def sfp_group():
    x0, x1, y0, y1 = SFP["x0"], SFP["x1"], SFP["y0"], SFP["y1"]
    g = []
    g.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0:.2f}" height="{y1-y0:.2f}" rx="0.22" fill="#242426" stroke="#0b0b0c" stroke-width="0.3"/>')
    g.append(f'<rect x="{x0+0.3}" y="{y0+0.3}" width="{x1-x0-0.6:.2f}" height="{y1-y0-0.6:.2f}" rx="0.16" fill="none" stroke="#343437" stroke-width="0.16"/>')
    # EMI finger serrations, top + right edge
    xs = x0 + 1.5
    while xs < x1 - 2.2:
        g.append(f'<rect x="{xs:.2f}" y="{y0+0.32:.2f}" width="1.25" height="0.62" fill="#0d0d0e"/>')
        xs += 2.25
    ys = y0 + 1.5
    while ys < y1 - 2.2:
        g.append(f'<rect x="{x1-0.95:.2f}" y="{ys:.2f}" width="0.62" height="1.25" fill="#0d0d0e"/>')
        ys += 2.25
    # dust plug / hinged cover
    cx0, cx1, cy0, cy1 = 75.15, 84.85, 11.55, 17.35
    g.append(f'<rect x="{cx0}" y="{cy0}" width="{cx1-cx0:.2f}" height="{cy1-cy0:.2f}" rx="0.38" fill="#38383b" stroke="#151517" stroke-width="0.22"/>')
    g.append(f'<rect x="{cx0+0.75}" y="{cy0+0.7}" width="{cx1-cx0-2.15:.2f}" height="{cy1-cy0-1.4:.2f}" rx="0.26" fill="#313134" stroke="#222225" stroke-width="0.18"/>')
    g.append(f'<line x1="{cx0+0.95}" y1="{cy0+0.92}" x2="{cx0+0.75+4.95:.2f}" y2="{cy0+0.92}" stroke="#4b4b4f" stroke-width="0.16"/>')
    # right-side thumb facet
    g.append(f'<polygon points="{cx1-1.45:.2f},{cy0+0.2:.2f} {cx1-0.25:.2f},{cy0+1.35:.2f} {cx1-0.25:.2f},{cy1-0.45:.2f} {cx1-1.45:.2f},{cy1-0.45:.2f}" fill="#303033" stroke="#202023" stroke-width="0.14"/>')
    g.append(f'<line x1="{cx1-1.45:.2f}" y1="{cy0+0.35:.2f}" x2="{cx1-0.35:.2f}" y2="{cy0+1.45:.2f}" stroke="#4d4d51" stroke-width="0.14"/>')
    # bezel shadow at top of recess
    g.append(f'<line x1="{x0+0.2}" y1="{y0+0.06}" x2="{x1-0.2}" y2="{y0+0.06}" stroke="#3c3c40" stroke-width="0.14"/>')
    return "".join(g)

def device_body():
    g = []
    # chassis
    g.append(f'<rect x="0" y="0" width="{W}" height="{H}" rx="0.6" fill="#2c2c2e" stroke="#101012" stroke-width="0.28"/>')
    g.append(f'<rect x="0.25" y="0.28" width="{W-0.5:.2f}" height="0.5" rx="0.25" fill="#55555a"/>')
    g.append(f'<rect x="0.25" y="{H-0.55:.2f}" width="{W-0.5:.2f}" height="0.4" rx="0.2" fill="#1c1c1e"/>')
    # vertical brushed shading bands (very subtle)
    for x in (70.5, 89.0):
        g.append(f'<line x1="{x}" y1="0.9" x2="{x}" y2="{H-0.9}" stroke="#313134" stroke-width="0.5"/>')
    # RJ45 metal frame
    x0, x1, y0, y1 = FRAME["x0"], FRAME["x1"], FRAME["y0"], FRAME["y1"]
    g.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0:.2f}" height="{y1-y0:.2f}" rx="0.28" fill="#d9d9d6" stroke="#8a8a86" stroke-width="0.2"/>')
    g.append(f'<line x1="{x0+0.35}" y1="{y0+0.22}" x2="{x1-0.35}" y2="{y0+0.22}" stroke="#f6f6f3" stroke-width="0.22"/>')
    g.append(f'<line x1="{x0+0.35}" y1="{y1-0.22}" x2="{x1-0.35}" y2="{y1-0.22}" stroke="#a8a8a4" stroke-width="0.22"/>')
    for cx in CX:
        g.append(port_group(cx))
    for (lx, ly) in LED_PORTS:
        g.append(led(lx, ly, 0.7))
    g.append(sfp_group())
    # silkscreen
    g.append(f'<text x="6.32" y="4.66" font-family="\'Arial Black\', Arial, Helvetica, sans-serif" font-weight="900" font-size="4.0" textLength="20.6" lengthAdjust="spacingAndGlyphs" fill="{SILK}">TP-LINK</text>')
    g.append(f'<text x="29.9" y="4.42" font-family="Arial, Helvetica, sans-serif" font-weight="500" font-size="2.25" textLength="23.5" lengthAdjust="spacing" fill="#e7e7e6">Web Managed PoE Switch</text>')
    g.append(f'<text x="83.6" y="4.02" font-family="Arial, Helvetica, sans-serif" font-weight="700" font-size="2.6" textLength="14.3" lengthAdjust="spacing" fill="{SILK}">TL-SG2105P</text>')
    for cx, tx in zip(CX, [13.35, 28.1, 42.6, 57.0]):
        g.append(f'<text x="{tx}" y="20.98" font-family="Arial, Helvetica, sans-serif" font-weight="600" font-size="2.5" text-anchor="middle" fill="{SILK}">{CX.index(cx)+1}</text>')
    # PoE bracket
    g.append(f'<path d="M13.76,21.15 V22.95 H32.35 M38.45,22.95 H57.44 V21.15" fill="none" stroke="#e8e8e6" stroke-width="0.3" stroke-linecap="round" stroke-linejoin="round"/>')
    g.append(f'<text x="35.4" y="23.62" font-family="Arial, Helvetica, sans-serif" font-weight="500" font-size="2.3" text-anchor="middle" textLength="4.5" lengthAdjust="spacingAndGlyphs" fill="{SILK}">PoE</text>')
    g.append(f'<text x="79.57" y="22.0" font-family="Arial, Helvetica, sans-serif" font-weight="500" font-size="2.45" text-anchor="middle" textLength="9.7" lengthAdjust="spacing" fill="{SILK}">5(Uplink)</text>')
    # status LEDs + labels
    g.append(f'<text x="93.8" y="7.98" font-family="Arial, Helvetica, sans-serif" font-weight="600" font-size="2.3" text-anchor="middle" textLength="7.3" lengthAdjust="spacing" fill="{SILK}">Link/Act</text>')
    g.append(f'<polygon points="90.15,10.6 91.05,9.72 91.05,11.48" fill="#f4f4f2"/>')
    g.append(led(93.62, 10.2, 0.86))
    g.append(led(93.63, 15.97, 0.86))
    g.append(f'<text x="93.6" y="19.55" font-family="Arial, Helvetica, sans-serif" font-weight="600" font-size="2.35" text-anchor="middle" textLength="5.7" lengthAdjust="spacing" fill="{SILK}">Power</text>')
    return "".join(g)

# ---------------- SVG helpers for sheet ----------------
def arrow_h(x, y, direction, size=1.25, color=DIM):
    # direction +1: arrow points right (tip at x,y). direction -1: points left.
    h = size * 0.32
    if direction > 0:
        pts = f"{x:.2f},{y:.2f} {x-size:.2f},{y-h:.2f} {x-size:.2f},{y+h:.2f}"
    else:
        pts = f"{x:.2f},{y:.2f} {x+size:.2f},{y-h:.2f} {x+size:.2f},{y+h:.2f}"
    return f'<polygon points="{pts}" fill="{color}"/>'

def arrow_v(x, y, direction, size=1.25, color=DIM):
    # direction +1: points down (tip at x,y); -1: points up
    w = size * 0.32
    if direction > 0:
        pts = f"{x:.2f},{y:.2f} {x-w:.2f},{y-size:.2f} {x+w:.2f},{y-size:.2f}"
    else:
        pts = f"{x:.2f},{y:.2f} {x-w:.2f},{y+size:.2f} {x+w:.2f},{y+size:.2f}"
    return f'<polygon points="{pts}" fill="{color}"/>'

def dim_chain(pts, labels, y, ext_top, ext_bot, ox, oy, fs=2.45, min_arrow_inside=True):
    """Horizontal chain dimensions between absolute panel x positions (internal mm)."""
    g = []
    for p in pts:
        X = ox + p
        g.append(f'<line x1="{X:.2f}" y1="{ext_top:.2f}" x2="{X:.2f}" y2="{ext_bot:.2f}" stroke="{DIM}" stroke-width="0.16"/>')
    g.append(f'<line x1="{ox+pts[0]:.2f}" y1="{y:.2f}" x2="{ox+pts[-1]:.2f}" y2="{y:.2f}" stroke="{DIM}" stroke-width="0.22"/>')
    for i in range(len(pts)-1):
        xa, xb = ox + pts[i], ox + pts[i+1]
        g.append(arrow_h(xa, y, -1))
        g.append(arrow_h(xb, y, +1))
        g.append(f'<text x="{(xa+xb)/2:.2f}" y="{y-1.15:.2f}" font-family="Arial, Helvetica, sans-serif" font-size="{fs}" text-anchor="middle" fill="{DIM}">{labels[i]}</text>')
    return "".join(g)

SHEET_W, SHEET_H = 150, 86
OX, OY = 24, 17   # panel origin on sheet
CHAIN = [0.0, 14.2, 28.95, 43.7, 58.45, 79.7, 100.0]
CHAIN_LBL = ["14.2", "14.75", "14.75", "14.75", "21.25", "20.3"]

def sheet_svg():
    g = []
    g.append(f'<rect x="0" y="0" width="{SHEET_W}" height="{SHEET_H}" fill="#ffffff"/>')
    g.append(f'<rect x="3.5" y="3.5" width="{SHEET_W-7}" height="{SHEET_H-7}" fill="none" stroke="#c8ccd2" stroke-width="0.25"/>')
    # panel
    g.append(f'<g transform="translate({OX},{OY})">{device_body()}</g>')
    # overall width dim (top)
    ytop = 10.2
    g.append(f'<line x1="{OX}" y1="{OY-1.3:.2f}" x2="{OX}" y2="{ytop-1.2:.2f}" stroke="{DIM}" stroke-width="0.16"/>')
    g.append(f'<line x1="{OX+W}" y1="{OY-1.3:.2f}" x2="{OX+W}" y2="{ytop-1.2:.2f}" stroke="{DIM}" stroke-width="0.16"/>')
    g.append(f'<line x1="{OX}" y1="{ytop}" x2="{OX+W}" y2="{ytop}" stroke="{DIM}" stroke-width="0.22"/>')
    g.append(arrow_h(OX, ytop, -1)); g.append(arrow_h(OX+W, ytop, +1))
    g.append(f'<rect x="{OX+W/2-9:.2f}" y="{ytop-3.1:.2f}" width="18" height="2.9" fill="#ffffff"/>')
    g.append(f'<text x="{OX+W/2}" y="{ytop-0.85:.2f}" font-family="Arial, Helvetica, sans-serif" font-size="2.7" font-weight="600" text-anchor="middle" fill="{DIM}">100</text>')
    # height dim (right)
    xr = OX + W + 10.5
    g.append(f'<line x1="{OX+W+1.2}" y1="{OY}" x2="{xr+1.4:.2f}" y2="{OY}" stroke="{DIM}" stroke-width="0.16"/>')
    g.append(f'<line x1="{OX+W+1.2}" y1="{OY+H}" x2="{xr+1.4:.2f}" y2="{OY+H}" stroke="{DIM}" stroke-width="0.16"/>')
    g.append(f'<line x1="{xr}" y1="{OY}" x2="{xr}" y2="{OY+H}" stroke="{DIM}" stroke-width="0.22"/>')
    g.append(arrow_v(xr, OY, -1)); g.append(arrow_v(xr, OY+H, +1))
    g.append(f'<text x="{xr+1.3:.2f}" y="{OY+H/2+0.9:.2f}" font-family="Arial, Helvetica, sans-serif" font-size="2.7" font-weight="600" fill="{DIM}">25</text>')
    # chain dims (bottom)
    yc = OY + H + 7.6
    g.append(dim_chain(CHAIN, CHAIN_LBL, yc, OY + H + 1.3, yc + 1.8, OX, OY))
    # notes
    g.append(f'<text x="{OX}" y="57.7" font-family="\'Microsoft YaHei\', \'PingFang SC\', Arial, sans-serif" font-size="2.15" fill="#4a4f57">注：单位 mm。外形 100×98×25（W×D×H，TP-LINK 官网规格参数）。端口中心线距顶边 12.5（机身高度居中）。</text>')
    g.append(f'<text x="{OX}" y="61.1" font-family="\'Microsoft YaHei\', \'PingFang SC\', Arial, sans-serif" font-size="2.15" fill="#4a4f57">端口间距及定位尺寸按官方产品图比例测算（标称 14.75 间距）；机柜开孔、导轨/挂装定位请以实物或官方外形图复核。</text>')
    # title block
    tb_y0, tb_y1 = 65.0, 81.5
    tb_x0, tb_x1 = OX, OX + W
    g.append(f'<rect x="{tb_x0}" y="{tb_y0}" width="{tb_x1-tb_x0}" height="{tb_y1-tb_y0}" fill="#fafbfc" stroke="#3c4046" stroke-width="0.3"/>')
    r1h = 8.0; r2h = tb_y1 - tb_y0 - r1h
    g.append(f'<line x1="{tb_x0}" y1="{tb_y0+r1h}" x2="{tb_x1}" y2="{tb_y0+r1h}" stroke="#3c4046" stroke-width="0.22"/>')
    c1 = [26, 28, 22, 10, 14]
    cols = []
    acc = tb_x0
    for w in c1:
        acc += w; cols.append(acc)
        if acc < tb_x1:
            g.append(f'<line x1="{acc}" y1="{tb_y0}" x2="{acc}" y2="{tb_y0+r1h}" stroke="#3c4046" stroke-width="0.22"/>')
    row1 = [("型号", "TL-SG2105P", 2.9, 700), ("名称", "全千兆云管理PoE交换机", 2.25, 500), ("视图", "正视图（前面板）", 2.05, 500), ("比例", "1:1", 2.5, 600), ("日期", "2026-12-18", 2.05, 500)]
    x = tb_x0
    for (lab, val, fs, wt), w in zip(row1, c1):
        g.append(f'<text x="{x+1.4:.2f}" y="{tb_y0+2.8:.2f}" font-family="\'Microsoft YaHei\', Arial, sans-serif" font-size="1.85" fill="#70767e">{lab}</text>')
        g.append(f'<text x="{x+1.4:.2f}" y="{tb_y0+6.45:.2f}" font-family="\'Microsoft YaHei\', Arial, sans-serif" font-size="{fs}" font-weight="{wt}" fill="{INK}">{html.escape(val)}</text>')
        x += w
    # row 2
    c2 = [26, 26, 48]
    acc = tb_x0
    for w in c2[:-1]:
        acc += w
        g.append(f'<line x1="{acc}" y1="{tb_y0+r1h}" x2="{acc}" y2="{tb_y1}" stroke="#3c4046" stroke-width="0.22"/>')
    row2 = [("外形尺寸（W×D×H）", "100×98×25 mm", 2.5, 600), ("端口中心线", "距顶边 12.5 mm", 2.3, 500), ("数据来源", "TP-LINK 官网规格参数 + 官方产品图测算", 2.15, 400)]
    x = tb_x0
    for (lab, val, fs, wt), w in zip(row2, c2):
        g.append(f'<text x="{x+1.4:.2f}" y="{tb_y0+r1h+2.8:.2f}" font-family="\'Microsoft YaHei\', Arial, sans-serif" font-size="1.85" fill="#70767e">{lab}</text>')
        g.append(f'<text x="{x+1.4:.2f}" y="{tb_y0+r1h+6.4:.2f}" font-family="\'Microsoft YaHei\', Arial, sans-serif" font-size="{fs}" font-weight="{wt}" fill="{INK}">{html.escape(val)}</text>')
        x += w
    body = "".join(g)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{SHEET_W}mm" height="{SHEET_H}mm" viewBox="0 0 {SHEET_W} {SHEET_H}" role="img" aria-label="TL-SG2105P 前面板正视图 100x25mm">
<title>TL-SG2105P 正视图（前面板，1:1）</title>
<desc>TP-LINK TL-SG2105P 全千兆云管理PoE交换机前面板正视图，外形 100x98x25mm，4个千兆RJ45 PoE端口加1个千兆SFP上联端口。</desc>
{body}
</svg>'''

def widget_svg():
    s = 5.8
    ox, oy = 14.0, 38.0
    Wp = 680
    panel_w = W * s
    panel_h = H * s
    # layout (px)
    dim_top_y = oy - 17
    panel_bot = oy + panel_h
    chain_y = panel_bot + 30
    note1_y = chain_y + 32
    Hp = note1_y + 16
    # dims in px directly
    def X(mm): return ox + mm * s
    def Y(mm): return oy + mm * s
    g = []
    g.append(f'<rect x="2" y="2" width="{Wp-4}" height="{Hp-4}" rx="10" fill="#ffffff" stroke="var(--border)" stroke-width="1"/>')
    g.append(f'<g transform="translate({ox},{oy}) scale({s})">{device_body()}</g>')
    # width dim
    g.append(f'<line x1="{ox}" y1="{oy-6}" x2="{ox}" y2="{dim_top_y-7}" stroke="{DIM}" stroke-width="1"/>')
    g.append(f'<line x1="{X(W)}" y1="{oy-6}" x2="{X(W)}" y2="{dim_top_y-7}" stroke="{DIM}" stroke-width="1"/>')
    g.append(f'<line x1="{ox}" y1="{dim_top_y}" x2="{X(W)}" y2="{dim_top_y}" stroke="{DIM}" stroke-width="1.3"/>')
    g.append(arrow_h(ox, dim_top_y, -1, 7)); g.append(arrow_h(X(W), dim_top_y, +1, 7))
    g.append(f'<rect x="{X(W/2)-18:.1f}" y="{dim_top_y-15}" width="36" height="14" fill="#ffffff"/>')
    g.append(f'<text x="{X(W/2):.1f}" y="{dim_top_y-4}" font-family="Arial, Helvetica, sans-serif" font-size="14" font-weight="500" text-anchor="middle" fill="{DIM}">100</text>')
    # height dim right, label horizontal
    xr = X(W) + 14
    g.append(f'<line x1="{X(W)+5}" y1="{oy}" x2="{xr+7}" y2="{oy}" stroke="{DIM}" stroke-width="1"/>')
    g.append(f'<line x1="{X(W)+5}" y1="{Y(H)}" x2="{xr+7}" y2="{Y(H)}" stroke="{DIM}" stroke-width="1"/>')
    g.append(f'<line x1="{xr}" y1="{oy}" x2="{xr}" y2="{Y(H)}" stroke="{DIM}" stroke-width="1.3"/>')
    g.append(arrow_v(xr, oy, -1, 7)); g.append(arrow_v(xr, Y(H), +1, 7))
    g.append(f'<text x="{xr+8}" y="{oy+panel_h/2+5:.1f}" font-family="Arial, Helvetica, sans-serif" font-size="14" font-weight="500" fill="{DIM}">25</text>')
    # chain dims
    g.append(f'<line x1="{ox}" y1="{chain_y}" x2="{X(W)}" y2="{chain_y}" stroke="{DIM}" stroke-width="1.3"/>')
    for p in CHAIN:
        g.append(f'<line x1="{X(p):.1f}" y1="{panel_bot+7}" x2="{X(p):.1f}" y2="{chain_y+10}" stroke="{DIM}" stroke-width="1"/>')
    for i in range(len(CHAIN)-1):
        xa, xb = X(CHAIN[i]), X(CHAIN[i+1])
        g.append(arrow_h(xa, chain_y, -1, 6)); g.append(arrow_h(xb, chain_y, +1, 6))
        g.append(f'<text x="{(xa+xb)/2:.1f}" y="{chain_y-6}" font-family="Arial, Helvetica, sans-serif" font-size="13" text-anchor="middle" fill="{DIM}">{CHAIN_LBL[i]}</text>')
    g.append(f'<text x="{ox}" y="{note1_y}" font-family="\'Microsoft YaHei\', \'PingFang SC\', Arial, sans-serif" font-size="13" fill="#5a6068">注：单位 mm；外形 100 × 98 × 25（W×D×H，官网规格）；端口中心线距顶边 12.5；间距按官方产品图测算。</text>')
    body = "".join(g)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="100%" viewBox="0 0 {Wp} {Hp}" role="img" aria-label="TL-SG2105P 前面板正视图，100×25mm，含端口定位尺寸">
<title>TL-SG2105P 前面板正视图（电气平面布局用）</title>
<desc>TP-LINK TL-SG2105P 全千兆云管理PoE交换机前面板正视图，外形 100×98×25mm，4个RJ45 PoE端口间距14.75mm，1个SFP上联端口，右侧Link/Act与Power指示灯。</desc>
{body}
</svg>'''

viewer_html = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>TL-SG2105P 正视图 · 电气平面布局用</title>
<style>
  :root{--bg:#eef1f5;--card:#fff;--ink:#1d2129;--sub:#5a6270;--line:#d7dce3;--accent:#1f5fb0;}
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.6 "Microsoft YaHei","PingFang SC",Segoe UI,Arial,sans-serif;}
  header{padding:16px 22px 10px;}
  h1{margin:0 0 4px;font-size:18px;font-weight:600;}
  .sub{color:var(--sub);font-size:13px;}
  .chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px;}
  .chip{background:#fff;border:1px solid var(--line);border-radius:6px;padding:2px 9px;font-size:12.5px;color:#333;}
  .chip b{font-weight:600;color:var(--accent);}
  .toolbar{display:flex;flex-wrap:wrap;gap:8px;padding:10px 22px;align-items:center;}
  button{font:inherit;font-size:13px;padding:5px 12px;border-radius:6px;border:1px solid var(--line);background:#fff;color:var(--ink);cursor:pointer;}
  button:hover{border-color:var(--accent);color:var(--accent);}
  button.on{background:var(--accent);border-color:var(--accent);color:#fff;}
  .stage{padding:4px 22px 26px;overflow:auto;}
  .sheet{background:#fff;border:1px solid var(--line);border-radius:8px;box-shadow:0 2px 10px rgba(20,30,50,.06);display:inline-block;padding:6px;}
  .sheet svg{display:block;height:auto;}
  .hint{color:var(--sub);font-size:12.5px;margin-top:8px;}
  @media print{
    body{background:#fff}
    header,.toolbar,.hint{display:none}
    .stage{padding:0;overflow:visible}
    .sheet{border:none;box-shadow:none;padding:0;border-radius:0}
    .sheet svg{width:150mm !important;height:86mm !important}
  }
</style>
</head>
<body>
<header>
  <h1>TL-SG2105P · 前面板正视图（电气平面布局用）</h1>
  <div class="sub">TP-LINK 全千兆云管理 PoE 交换机 ｜ 商用版（另有 TL-SG2105P 工业级 137×100×38 mm，需另行出图）</div>
  <div class="chips">
    <span class="chip">外形 <b>100 × 98 × 25 mm</b>（W×D×H）</span>
    <span class="chip">端口 <b>4× Gigabit RJ45 (PoE) + 1× Gigabit SFP</b></span>
    <span class="chip">端口间距 <b>14.75 mm</b>，1号口距左边 <b>14.2 mm</b></span>
    <span class="chip">SFP 中心距左边 <b>79.7 mm</b></span>
    <span class="chip">端口中心线距顶边 <b>12.5 mm</b></span>
  </div>
</header>
<div class="toolbar">
  <button id="zin">放大 ＋</button>
  <button id="zout">缩小 －</button>
  <button id="fit">适应窗口</button>
  <button id="gridBtn">显示 1 mm 网格</button>
  <button id="expSvg">导出 SVG</button>
  <button id="expPng">导出 PNG（10 px/mm）</button>
  <button id="printBtn">打印 1:1（A4 横向）</button>
  <span class="hint" style="margin:0 0 0 6px">图纸单位 mm，SVG 原始尺寸 150×86 mm，1:1 打印时 1 单位 = 1 mm</span>
</div>
<div class="stage">
  <div class="sheet" id="sheet">
__SVG__
  </div>
  <div class="hint">数据来源：TP-LINK 中国官网 TL-SG2105P 规格参数页（壳体尺寸 100×98×25 mm）+ 官方产品图比例测算；端口间距等标称值已按官方图校准。标称尺寸用于布局定位，机柜开孔/安装请以实物复核。</div>
</div>
<script>
(function(){
  var svg = document.querySelector('#sheet svg');
  var baseW = 150 * 3.4; // css px at zoom 1
  var zoom = 1;
  function applyZoom(){ svg.style.width = (baseW*zoom) + 'px'; svg.style.height = 'auto'; }
  document.getElementById('zin').onclick = function(){ zoom = Math.min(4, zoom*1.2); applyZoom(); };
  document.getElementById('zout').onclick = function(){ zoom = Math.max(0.4, zoom/1.2); applyZoom(); };
  document.getElementById('fit').onclick = function(){ zoom = 1; applyZoom(); };
  applyZoom();

  // grid layer (1 mm light, 5 mm darker)
  var NS = 'http://www.w3.org/2000/svg';
  var defs = svg.querySelector('defs') || svg.insertBefore(document.createElementNS(NS,'defs'), svg.firstChild);
  var pat = document.createElementNS(NS,'pattern');
  pat.setAttribute('id','mmGrid'); pat.setAttribute('width','5'); pat.setAttribute('height','5'); pat.setAttribute('patternUnits','userSpaceOnUse');
  pat.innerHTML = '<path d="M0,0H5M0,0V5" stroke="#c9d6e8" stroke-width="0.12" fill="none"/><path d="M0,0H1M0,0V1" stroke="#e3eaf4" stroke-width="0.3" fill="none"/><path d="M0,0H5M0,0V5" stroke="#9fb6d6" stroke-width="0.2" fill="none"/>';
  defs.appendChild(pat);
  var g = document.createElementNS(NS,'g');
  g.setAttribute('id','gridLayer'); g.setAttribute('style','display:none');
  var r = document.createElementNS(NS,'rect');
  r.setAttribute('x','3.5'); r.setAttribute('y','3.5'); r.setAttribute('width','143'); r.setAttribute('height','79');
  r.setAttribute('fill','url(#mmGrid)'); g.appendChild(r);
  svg.appendChild(g);
  var on = false;
  document.getElementById('gridBtn').onclick = function(){
    on = !on; g.setAttribute('style', on ? '' : 'display:none');
    this.classList.toggle('on', on); this.textContent = on ? '隐藏 1 mm 网格' : '显示 1 mm 网格';
  };

  function download(blob, name){
    var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click(); setTimeout(function(){ URL.revokeObjectURL(a.href); a.remove(); }, 400);
  }
  document.getElementById('expSvg').onclick = function(){
    var clone = svg.cloneNode(true);
    var gl = clone.querySelector('#gridLayer'); if (gl) gl.remove();
    var s = new XMLSerializer().serializeToString(clone);
    download(new Blob(['<?xml version="1.0" encoding="UTF-8"?>\n' + s], {type:'image/svg+xml'}), 'TL-SG2105P_front-view.svg');
  };
  document.getElementById('expPng').onclick = function(){
    var clone = svg.cloneNode(true);
    var gl = clone.querySelector('#gridLayer'); if (gl) gl.remove();
    clone.setAttribute('width','1500'); clone.setAttribute('height','860');
    var s = new XMLSerializer().serializeToString(clone);
    var img = new Image();
    img.onload = function(){
      var c = document.createElement('canvas'); c.width = 1500; c.height = 860;
      var ctx = c.getContext('2d'); ctx.fillStyle = '#fff'; ctx.fillRect(0,0,1500,860); ctx.drawImage(img,0,0);
      c.toBlob(function(b){ download(b, 'TL-SG2105P_front-view_10px-per-mm.png'); }, 'image/png');
    };
    img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(s);
  };
  document.getElementById('printBtn').onclick = function(){ window.print(); };
})();
</script>
</body>
</html>
'''

svg_sheet = sheet_svg()
with open(os.path.join(OUT, "TL-SG2105P_front-view.svg"), "w", encoding="utf-8") as f:
    f.write(svg_sheet)
with open(os.path.join(OUT, "TL-SG2105P_front-view.html"), "w", encoding="utf-8") as f:
    f.write(viewer_html.replace("__SVG__", svg_sheet))
with open(r"C:/Users/20504/WorkBuddy/2026-12-18-18-18-41/output/TL-SG2105P/_widget.svg", "w", encoding="utf-8") as f:
    f.write(widget_svg())
print("ok", os.listdir(OUT))
