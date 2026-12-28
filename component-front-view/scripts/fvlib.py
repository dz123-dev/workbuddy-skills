# -*- coding: utf-8 -*-
"""Small dual-backend front-view library: primitives -> SVG sheet + DXF (ezdxf) for tall/narrow devices.
Primitive coords are panel-local mm (x right, y down). DXF Y is flipped.
"""
import os, math, html as _html
import ezdxf
from ezdxf.enums import TextEntityAlignment
from PIL import ImageFont

FONT_DIR = r"C:\Windows\Fonts"
FONTS = {"LATIN": "arial.ttf", "LATIN_B": "arialbd.ttf", "LATIN_BLK": "ariblk.ttf", "CJK": "simhei.ttf", "SERIF": "times.ttf"}
_pil = {}

# ---------------------------------------------------------------- primitives
def rect(x, y, w, h, fill=None, stroke=None, sw=0.2, rx=0, layer="BODY", hl=None):
    fill = None if fill in ("none", "") else fill
    stroke = None if stroke in ("none", "") else stroke
    return {"t": "rect", "x": x, "y": y, "w": w, "h": h, "fill": fill, "stroke": stroke, "sw": sw, "rx": rx, "layer": layer, "hl": hl or (layer + "_FILL")}

def poly(pts, fill=None, stroke=None, sw=0.2, close=True, layer="BODY", hl=None):
    fill = None if fill in ("none", "") else fill
    stroke = None if stroke in ("none", "") else stroke
    return {"t": "poly", "pts": pts, "fill": fill, "stroke": stroke, "sw": sw, "close": close, "layer": layer, "hl": hl or (layer + "_FILL")}

def line(x1, y1, x2, y2, stroke="#202020", sw=0.2, layer="DETAIL"):
    stroke = None if stroke in ("none", "") else stroke
    return {"t": "line", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "stroke": stroke, "sw": sw, "layer": layer}

def circle(cx, cy, r, fill=None, stroke=None, sw=0.2, layer="DETAIL", hl=None):
    fill = None if fill in ("none", "") else fill
    stroke = None if stroke in ("none", "") else stroke
    return {"t": "circle", "cx": cx, "cy": cy, "r": r, "fill": fill, "stroke": stroke, "sw": sw, "layer": layer, "hl": hl or (layer + "_FILL")}

def text(s, x, y, fs, fill="#202020", weight=400, anchor="start", font="LATIN", width=None, layer="SILK", rot=0):
    return {"t": "text", "s": s, "x": x, "y": y, "fs": fs, "fill": fill, "weight": weight, "anchor": anchor, "font": font, "width": width, "layer": layer, "rot": rot}

def hex2rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

def svg_family(font):
    if font == "BLACK":
        return "'Arial Black', Arial, Helvetica, sans-serif"
    if font == "CJK":
        return "'Microsoft YaHei', 'PingFang SC', Arial, sans-serif"
    if font == "SERIF":
        return "'Times New Roman', 'SimSun', serif"
    return "Arial, Helvetica, sans-serif"

def esc(s):
    return _html.escape(str(s), quote=True)

# ---------------------------------------------------------------- SVG backend
def prims_svg(prims, ox, oy, s=1.0, uid=""):
    out = [f'<g transform="translate({ox:.2f},{oy:.2f}) scale({s:.4f})">']
    for p in prims:
        t = p["t"]
        if t == "rect":
            rx = p["rx"]
            out.append(f'<rect x="{p["x"]:.2f}" y="{p["y"]:.2f}" width="{p["w"]:.2f}" height="{p["h"]:.2f}"' +
                       (f' rx="{rx:.2f}"' if rx else "") +
                       (f' fill="{p["fill"]}"' if p["fill"] else ' fill="none"') +
                       (f' stroke="{p["stroke"]}" stroke-width="{p["sw"]:.2f}"' if p["stroke"] else "") + "/>")
        elif t == "poly":
            pts = " ".join(f"{x:.2f},{y:.2f}" for x, y in p["pts"])
            tag = "polygon" if p["close"] else "polyline"
            out.append(f'<{tag} points="{pts}"' +
                       (f' fill="{p["fill"]}"' if p["fill"] else ' fill="none"') +
                       (f' stroke="{p["stroke"]}" stroke-width="{p["sw"]:.2f}" stroke-linejoin="round"' if p["stroke"] else "") + "/>")
        elif t == "line":
            out.append(f'<line x1="{p["x1"]:.2f}" y1="{p["y1"]:.2f}" x2="{p["x2"]:.2f}" y2="{p["y2"]:.2f}" stroke="{p["stroke"]}" stroke-width="{p["sw"]:.2f}"/>')
        elif t == "circle":
            out.append(f'<circle cx="{p["cx"]:.2f}" cy="{p["cy"]:.2f}" r="{p["r"]:.2f}"' +
                       (f' fill="{p["fill"]}"' if p["fill"] else ' fill="none"') +
                       (f' stroke="{p["stroke"]}" stroke-width="{p["sw"]:.2f}"' if p["stroke"] else "") + "/>")
        elif t == "text":
            fam = svg_family(p["font"])
            wt = 900 if p["font"] == "BLACK" else p["weight"]
            x = p["x"]; y = p["y"]
            extra = ""
            if p["width"]:
                extra += f' textLength="{p["width"]:.2f}" lengthAdjust="spacingAndGlyphs"'
            rot = p.get("rot", 0) or 0
            tr = f' transform="rotate({-rot:.1f} {x:.2f} {y:.2f})"' if rot else ""
            out.append(f'<text x="{x:.2f}" y="{y:.2f}" font-family="{fam}" font-size="{p["fs"]:.2f}" font-weight="{wt}" text-anchor="{p["anchor"]}" fill="{p["fill"]}"{extra}{tr}>{esc(p["s"])}</text>')
    out.append("</g>")
    return "".join(out)

# ---------------------------------------------------------------- DXF backend
class DxfBuilder:
    def __init__(self, sheet_w, sheet_h, dev_name):
        self.W, self.H = sheet_w, sheet_h
        self.doc = ezdxf.new("R2013")
        self.doc.units = ezdxf.units.MM
        self.doc.header["$INSUNITS"] = 4
        self.doc.header["$MEASUREMENT"] = 1
        self.doc.header["$LUNITS"] = 2
        self.msp = self.doc.modelspace()
        self.layers = {}
        self.dims = []
        for name, font in [("LATIN", "arial.ttf"), ("LATIN_B", "arialbd.ttf"), ("LATIN_BLK", "ariblk.ttf"), ("CJK", "simhei.ttf"), ("SERIF", "times.ttf")]:
            st = self.doc.styles.new(name, dxfattribs={"font": font})
            st.dxf.width = 1.0

    def layer(self, name, rgb=None, lw=13, aci=7):
        if name in self.layers:
            return name
        lay = self.doc.layers.add(name, color=aci)
        if rgb:
            lay.rgb = hex2rgb(rgb) if isinstance(rgb, str) else rgb
        lay.dxf.lineweight = lw
        self.layers[name] = True
        return name

    def _style(self, p):
        if p["font"] == "BLACK":
            return "LATIN_BLK"
        if p["font"] == "CJK":
            return "CJK"
        if p["font"] == "SERIF":
            return "SERIF"
        return "LATIN_B" if p["weight"] >= 600 else "LATIN"

    def text_entity(self, layout, p, x, y, fs, layer, style, wf=1.0, anchor="start"):
        attrs = {"layer": layer, "style": style, "width": wf}
        if p.get("rot"):
            attrs["rotation"] = p["rot"]
        t = layout.add_text(p["s"], height=fs * 0.72, dxfattribs=attrs)
        al = {"start": TextEntityAlignment.LEFT, "middle": TextEntityAlignment.CENTER, "end": TextEntityAlignment.RIGHT}[anchor]
        t.set_placement((x, y), align=al)
        return t

    def device(self, prims, ox, oy):
        """place device primitives; (ox, oy) = panel top-left on sheet (y down)."""
        W, H = self.W, self.H
        def P(x, y):
            return (ox + x, H - (oy + y))
        for p in prims:
            t = p["t"]
            lay = p["layer"]
            if t == "rect":
                x0, y0 = P(p["x"], p["y"])
                x1, y1 = P(p["x"] + p["w"], p["y"] + p["h"])
                self.layer(lay, p["stroke"] or "#202020", 18)
                attrs = {"layer": lay}
                if p["stroke"]:
                    attrs["lineweight"] = max(13, int(round(p["sw"] * 100)))
                if p["rx"]:
                    r = min(p["rx"], p["w"] / 2, p["h"] / 2)
                    b = math.tan(math.radians(90) / 4)
                    # bulge sign = CCW(+)/CW(-) in DXF y-up space for this clockwise vertex order
                    verts = [(x0 + r, y0, 0), (x1 - r, y0, -b), (x1, y0 - r, 0), (x1, y1 + r, -b),
                             (x1 - r, y1, 0), (x0 + r, y1, b), (x0, y1 + r, 0), (x0, y0 - r, -b)]
                    self.msp.add_lwpolyline(verts, format="xyb", close=True, dxfattribs=attrs)
                else:
                    re_ = self.msp.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True, dxfattribs=attrs)
                    if p["stroke"]:
                        re_.rgb = hex2rgb(p["stroke"])
                if p["fill"]:
                    self.hatch(p["hl"], p["fill"], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
            elif t == "poly":
                pts = [P(x, y) for x, y in p["pts"]]
                self.layer(lay, p["stroke"] or "#202020", 18)
                attrs = {"layer": lay}
                if p["stroke"]:
                    attrs["lineweight"] = max(13, int(round(p["sw"] * 100)))
                pe = self.msp.add_lwpolyline(pts, close=p["close"], dxfattribs=attrs)
                if p["stroke"]:
                    pe.rgb = hex2rgb(p["stroke"])
                if p["fill"]:
                    self.hatch(p["hl"], p["fill"], pts)
            elif t == "line":
                self.layer(lay, p["stroke"], max(13, int(round(p["sw"] * 100))))
                le = self.msp.add_line(P(p["x1"], p["y1"]), P(p["x2"], p["y2"]), dxfattribs={"layer": lay, "lineweight": max(13, int(round(p["sw"] * 100)))})
                if p["stroke"]:
                    le.rgb = hex2rgb(p["stroke"])
            elif t == "circle":
                self.layer(lay, p["stroke"] or p["fill"], 18)
                ce = self.msp.add_circle(P(p["cx"], p["cy"]), p["r"], dxfattribs={"layer": lay, "lineweight": max(13, int(round(p["sw"] * 100)))})
                if p["stroke"] or p["fill"]:
                    ce.rgb = hex2rgb(p["stroke"] or p["fill"])
                if p["fill"]:
                    # circle approximated by 24-gon hatch
                    pts = [P(p["cx"] + p["r"] * math.cos(2 * math.pi * i / 24), p["cy"] + p["r"] * math.sin(2 * math.pi * i / 24)) for i in range(24)]
                    self.hatch(p["hl"], p["fill"], pts)
            elif t == "text":
                style = self._style(p)
                wf = 1.0
                if p["width"]:
                    nat = natural_width(p["s"], style, p["fs"] * 0.72)
                    if nat and nat > 0:
                        wf = max(0.55, min(1.6, p["width"] / nat))
                self.layer(lay, p["fill"], 13)
                te = self.text_entity(self.msp, p, *P(p["x"], p["y"]), p["fs"], lay, style, wf, p["anchor"])
                te.rgb = hex2rgb(p["fill"])

    def hatch(self, layer, color, pts):
        self.layer(layer, color, 0)
        h = self.msp.add_hatch(color=256, dxfattribs={"layer": layer})
        h.rgb = hex2rgb(color)
        h.paths.add_polyline_path(pts, is_closed=True)

    def sheet_text(self, s, x, ydown, fs, fill, style="CJK", anchor="start", max_w=None, layer="NOTES", weight=400):
        X, Y = x, self.H - ydown
        self.layer(layer, fill, 13)
        st = style if style != "LATIN" else ("LATIN_B" if weight >= 600 else "LATIN")
        wf = 1.0
        if max_w:
            nat = natural_width(s, st, fs * 0.72)
            if nat and nat > 0 and nat > max_w:
                wf = max(0.6, max_w / nat * 0.92)
        te = self.text_entity(self.msp, {"s": s}, X, Y, fs, layer, st, wf, anchor)
        te.rgb = hex2rgb(fill)

    def sheet_rect(self, x, ydown, w, h, layer, stroke="#3c4046", sw=0.3, fill=None):
        self.layer(layer, stroke, 25)
        x0, x1 = x, x + w
        y1, y0 = self.H - ydown, self.H - (ydown + h)
        self.msp.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True, dxfattribs={"layer": layer})
        if fill:
            self.hatch(layer + "_FILL", fill, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

    def sheet_line(self, x1, y1d, x2, y2d, layer, sw=0.22, stroke="#3c4046"):
        self.layer(layer, stroke, max(13, int(sw * 100)))
        le = self.msp.add_line((x1, self.H - y1d), (x2, self.H - y2d), dxfattribs={"layer": layer, "lineweight": 18})
        le.rgb = hex2rgb(stroke)

    def finalize(self, path):
        self.doc.header["$EXTMIN"] = (0.0, 0.0, 0.0)
        self.doc.header["$EXTMAX"] = (self.W, self.H, 0.0)
        self.doc.set_modelspace_vport(height=self.H + 14, center=(self.W / 2, self.H / 2))
        aud = self.doc.audit()
        self.doc.saveas(path)
        return len(aud.errors)

def natural_width(s, style, h_cap):
    fn = os.path.join(FONT_DIR, FONTS[style])
    try:
        if fn not in _pil:
            _pil[fn] = ImageFont.truetype(fn, 200)
        return _pil[fn].getlength(s) / 200.0 * (h_cap / 0.72)
    except Exception:
        return None


# ---------------------------------------------------------------- sheet builder (tall / narrow parts)
def _arrow_h(x, y, direction, size=1.25, color="#1f5fb0"):
    h = size * 0.32
    if direction > 0:
        pts = f"{x:.2f},{y:.2f} {x-size:.2f},{y-h:.2f} {x-size:.2f},{y+h:.2f}"
    else:
        pts = f"{x:.2f},{y:.2f} {x+size:.2f},{y-h:.2f} {x+size:.2f},{y+h:.2f}"
    return f'<polygon points="{pts}" fill="{color}"/>'

def _arrow_v(x, y, direction, size=1.25, color="#1f5fb0"):
    w = size * 0.32
    if direction > 0:
        pts = f"{x:.2f},{y:.2f} {x-w:.2f},{y-size:.2f} {x+w:.2f},{y-size:.2f}"
    else:
        pts = f"{x:.2f},{y:.2f} {x-w:.2f},{y+size:.2f} {x+w:.2f},{y+size:.2f}"
    return f'<polygon points="{pts}" fill="{color}"/>'

def build_sheet(prims, meta, out_svg, out_dxf, mono=False):
    W, H = meta["W"], meta["H"]
    OX, OY = 22.0, 22.0
    TW = 92.0
    RX = OX + W + 26.0
    SW = RX + TW + 6.0
    chain = meta.get("chain")  # [positions..., labels...] -> (xs, labels)
    y_chain = OY + H + 8.0
    tb_h = 37.0
    notes = meta.get("notes", [])
    notes_h = 6.0 + 4.3 * len(notes)
    SH = max(OY + H + (10.0 if chain else 12.0), notes_h + 8 + tb_h + 16.0) + 6.0
    tb_y = SH - 8.0 - tb_h
    if mono:
        DIM = "#111111"; C_COL = "#111111"; C_NOTE = "#1a1a1a"; C_LAB = "#333333"; TB_FILL = None; C_BORD = "#111111"
    else:
        DIM = "#1f5fb0"; C_COL = "#3c4046"; C_NOTE = "#4a4f57"; C_LAB = "#70767e"; TB_FILL = "#fafbfc"; C_BORD = "#c8ccd2"

    # -------- SVG
    g = []
    g.append(f'<rect x="0" y="0" width="{SW:.1f}" height="{SH:.1f}" fill="#ffffff"/>')
    g.append(f'<rect x="3.5" y="3.5" width="{SW-7:.1f}" height="{SH-7:.1f}" fill="none" stroke="{C_BORD}" stroke-width="0.25"/>')
    g.append(prims_svg(prims, OX, OY, 1.0))
    # width dim
    yw = 11.5
    g.append(f'<line x1="{OX}" y1="{OY-1.3:.2f}" x2="{OX}" y2="{yw-1.2}" stroke="{DIM}" stroke-width="0.16"/>')
    g.append(f'<line x1="{OX+W}" y1="{OY-1.3:.2f}" x2="{OX+W}" y2="{yw-1.2}" stroke="{DIM}" stroke-width="0.16"/>')
    g.append(f'<line x1="{OX}" y1="{yw}" x2="{OX+W}" y2="{yw}" stroke="{DIM}" stroke-width="0.22"/>')
    g.append(_arrow_h(OX, yw, -1)); g.append(_arrow_h(OX+W, yw, +1))
    g.append(f'<text x="{OX+W/2:.2f}" y="{yw-0.9:.2f}" font-family="Arial, Helvetica, sans-serif" font-size="2.5" font-weight="600" text-anchor="middle" fill="{DIM}">{meta["w_label"]}</text>')
    # height dim (text horizontal, right of the line)
    xr = OX + W + 9.0
    g.append(f'<line x1="{OX+W+1.2:.2f}" y1="{OY}" x2="{xr+1.4:.2f}" y2="{OY}" stroke="{DIM}" stroke-width="0.16"/>')
    g.append(f'<line x1="{OX+W+1.2:.2f}" y1="{OY+H}" x2="{xr+1.4:.2f}" y2="{OY+H}" stroke="{DIM}" stroke-width="0.16"/>')
    g.append(f'<line x1="{xr}" y1="{OY}" x2="{xr}" y2="{OY+H}" stroke="{DIM}" stroke-width="0.22"/>')
    g.append(_arrow_v(xr, OY, -1)); g.append(_arrow_v(xr, OY+H, +1))
    g.append(f'<text x="{xr+1.3:.2f}" y="{OY+H/2+0.9:.2f}" font-family="Arial, Helvetica, sans-serif" font-size="2.5" font-weight="600" fill="{DIM}">{meta["h_label"]}</text>')
    # chain dims
    if chain:
        xs, labels = chain
        g.append(f'<line x1="{OX+min(xs):.2f}" y1="{OY+H+1.3:.2f}" x2="{OX+max(xs):.2f}" y2="{OY+H+1.3:.2f}" stroke="{DIM}" stroke-width="0.16"/>')
        for x in xs:
            g.append(f'<line x1="{OX+x:.2f}" y1="{OY+H+1.3:.2f}" x2="{OX+x:.2f}" y2="{y_chain+1.8:.2f}" stroke="{DIM}" stroke-width="0.16"/>')
        g.append(f'<line x1="{OX+xs[0]:.2f}" y1="{y_chain:.2f}" x2="{OX+xs[-1]:.2f}" y2="{y_chain:.2f}" stroke="{DIM}" stroke-width="0.22"/>')
        for i, lb in enumerate(labels):
            xa, xb = OX + xs[i], OX + xs[i+1]
            g.append(_arrow_h(xa, y_chain, -1)); g.append(_arrow_h(xb, y_chain, +1))
            g.append(f'<text x="{(xa+xb)/2:.2f}" y="{y_chain-1.0:.2f}" font-family="Arial, Helvetica, sans-serif" font-size="2.3" text-anchor="middle" fill="{DIM}">{lb}</text>')
    # notes
    ny = 6.0
    g.append(f'<text x="{RX}" y="{ny:.2f}" font-family="\'Microsoft YaHei\', Arial, sans-serif" font-size="2.7" font-weight="600" fill="{C_COL}">说明</text>')
    for i, ln in enumerate(notes):
        g.append(f'<text x="{RX}" y="{ny+4.6*(i+1):.2f}" font-family="\'Microsoft YaHei\', Arial, sans-serif" font-size="2.15" fill="{C_NOTE}">{esc(ln)}</text>')
    # title block
    tx0, ty0, tw, th = RX, tb_y, TW, tb_h
    g.append(f'<rect x="{tx0}" y="{ty0}" width="{tw}" height="{th}" fill="{TB_FILL or "none"}" stroke="{C_COL}" stroke-width="0.3"/>')
    rows = meta["tb_rows"]  # list of (label, value, fs, weight, font)
    yy = ty0
    for i, (lab, val, fs, wt, fnt) in enumerate(rows):
        rh = 6.2 if i < len(rows) - 1 else th - 6.2 * (len(rows) - 1)
        if i:
            g.append(f'<line x1="{tx0}" y1="{yy:.2f}" x2="{tx0+tw}" y2="{yy:.2f}" stroke="{C_COL}" stroke-width="0.2"/>')
        fam = svg_family(fnt)
        wt2 = 900 if fnt == "BLACK" else wt
        g.append(f'<text x="{tx0+1.6:.2f}" y="{yy+2.55:.2f}" font-family="\'Microsoft YaHei\', Arial, sans-serif" font-size="1.8" fill="{C_LAB}">{esc(lab)}</text>')
        g.append(f'<text x="{tx0+1.6:.2f}" y="{yy+5.55:.2f}" font-family="{fam}" font-size="{fs}" font-weight="{wt2}" fill="{C_COL}">{esc(val)}</text>')
        yy += rh
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{SW:.1f}mm" height="{SH:.1f}mm" viewBox="0 0 {SW:.1f} {SH:.1f}" role="img" aria-label="{esc(meta["model"])} front view"><title>{esc(meta["model"])} 正视图</title>{"".join(g)}</svg>'
    open(out_svg, "w", encoding="utf-8").write(svg)

    # -------- DXF
    db = DxfBuilder(SW, SH, meta["model"])
    db.device(prims, OX, OY)
    db.layer("DIM", DIM, 18, aci=5 if not mono else 7)
    db.dimstyles = db.doc.dimstyles.new("E-STD", dxfattribs={
        "dimtxt": 2.3, "dimasz": 1.4, "dimexo": 1.0, "dimexe": 1.2, "dimgap": 0.6, "dimtad": 1, "dimdec": 2,
        "dimtxsty": "LATIN", "dimlfac": 1.0, "dimscale": 1.0, "dimclrd": 256, "dimclre": 256, "dimclrt": 256, "dimtih": 0, "dimtoh": 0})
    dims = []
    y_edge_top = SH - OY
    y_edge_bot = SH - (OY + H)
    dims.append(db.msp.add_linear_dim(base=(OX + W / 2, SH - yw), p1=(OX, y_edge_top), p2=(OX + W, y_edge_top), angle=0, text=meta["w_label"], dimstyle="E-STD", dxfattribs={"layer": "DIM"}))
    dims.append(db.msp.add_linear_dim(base=(xr, SH - (OY + H / 2)), p1=(OX + W, y_edge_bot), p2=(OX + W, y_edge_top), angle=90, text=meta["h_label"], dimstyle="E-STD", dxfattribs={"layer": "DIM"}))
    if chain:
        xs, labels = chain
        for i, lb in enumerate(labels):
            xa, xb = OX + xs[i], OX + xs[i + 1]
            dims.append(db.msp.add_linear_dim(base=((xa + xb) / 2, SH - y_chain), p1=(xa, y_edge_bot), p2=(xb, y_edge_bot), angle=0, text=lb, dimstyle="E-STD", dxfattribs={"layer": "DIM"}))
    for d in dims:
        d.render()
    # notes
    db.sheet_text("说明", RX, ny, 2.7, C_COL, "CJK", layer="NOTES", max_w=TW, weight=600)
    for i, ln in enumerate(notes):
        db.sheet_text(ln, RX, ny + 4.6 * (i + 1), 2.15, C_NOTE, "CJK", layer="NOTES", max_w=TW * 0.99)
    # title block
    db.sheet_rect(tx0, ty0, tw, th, "TITLE", stroke=C_COL, fill=TB_FILL)
    yy = ty0
    for i, (lab, val, fs, wt, fnt) in enumerate(rows):
        rh = 6.2 if i < len(rows) - 1 else th - 6.2 * (len(rows) - 1)
        if i:
            db.sheet_line(tx0, yy, tx0 + tw, yy, "TITLE", 0.2, stroke=C_COL)
        db.sheet_text(lab, tx0 + 1.6, yy + 2.55, 1.8, C_LAB, "CJK", layer="TITLE_LABEL", max_w=tw - 3)
        st = "CJK" if fnt == "CJK" else ("LATIN_BLK" if fnt == "BLACK" else ("LATIN_B" if wt >= 600 else "LATIN"))
        db.sheet_text(val, tx0 + 1.6, yy + 5.55, fs, C_COL, st, layer="TITLE_TEXT", max_w=tw - 3)
        yy += rh
    errs = db.finalize(out_dxf)
    return {"SW": SW, "SH": SH, "audit_errors": errs}
