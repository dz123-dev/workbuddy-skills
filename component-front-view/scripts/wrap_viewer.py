# -*- coding: utf-8 -*-
"""Wrap a 1:1 (mm) front-view SVG sheet into a standalone interactive HTML viewer.

Usage:
  python wrap_viewer.py --svg out/MODEL_front-view.svg --out out/MODEL_front-view.html \
      --title "MODEL · 前面板正视图（电气平面布局用）" --sub "品牌 品类 ｜ 版本说明" \
      --chip "外形=100 × 98 × 25 mm（W×D×H）" --chip "端口=4× RJ45 + 1× SFP" \
      --note "数据来源：……"

The SVG root must carry width/height in mm (e.g. width="150mm" height="86mm" viewBox="0 0 150 86").
"""
import argparse, os, re, sys, html


def parse_mm(svg_text):
    m = re.search(r'<svg[^>]*\bwidth="([\d.]+)mm"[^>]*\bheight="([\d.]+)mm"', svg_text)
    if not m:
        m2 = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg_text)
        if not m2:
            raise SystemExit("SVG 缺少 mm 尺寸或 viewBox，无法确定图纸大小")
        return float(m2.group(1)), float(m2.group(2))
    return float(m.group(1)), float(m.group(2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--svg", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--sub", default="")
    ap.add_argument("--chip", action="append", default=[], help="label=value，可重复")
    ap.add_argument("--note", default="")
    ap.add_argument("--template", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "viewer_template.html"))
    ap.add_argument("--filebase", default="")
    a = ap.parse_args()

    svg = open(a.svg, encoding="utf-8").read()
    # drop XML prolog / doctype if present so it can be inlined
    svg = re.sub(r'<\?xml[^>]*\?>', '', svg).strip()
    svg = re.sub(r'<!DOCTYPE[^>]*>', '', svg).strip()
    mm_w, mm_h = parse_mm(svg)

    chips = []
    for c in a.chip:
        if "=" in c:
            k, v = c.split("=", 1)
            chips.append('<span class="chip">%s <b>%s</b></span>' % (html.escape(k), html.escape(v)))
        else:
            chips.append('<span class="chip">%s</span>' % html.escape(c))
    base = a.filebase or os.path.splitext(os.path.basename(a.svg))[0].replace("_front-view", "")

    tpl = open(a.template, encoding="utf-8").read()
    rep = {
        "%%TITLE%%": html.escape(a.title),
        "%%SUB%%": html.escape(a.sub),
        "%%CHIPS%%": "\n    ".join(chips),
        "%%NOTE%%": html.escape(a.note),
        "%%SVG%%": svg,
        "%%MM_W%%": ("%g" % mm_w),
        "%%MM_H%%": ("%g" % mm_h),
        "%%BASE_W%%": ("%g" % round(mm_w * 5.2, 1)),
        "%%GRID_W%%": ("%g" % (mm_w - 7)),
        "%%GRID_H%%": ("%g" % (mm_h - 7)),
        "%%PNG_W%%": str(int(round(mm_w * 10))),
        "%%PNG_H%%": str(int(round(mm_h * 10))),
        "%%FILEBASE%%": base.replace("'", ""),
    }
    for k, v in rep.items():
        tpl = tpl.replace(k, v)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    open(a.out, "w", encoding="utf-8").write(tpl)
    print("written:", a.out, "(%.1f x %.1f mm)" % (mm_w, mm_h))


if __name__ == "__main__":
    main()
