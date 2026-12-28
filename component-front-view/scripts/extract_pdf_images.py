# -*- coding: utf-8 -*-
"""Extract embedded JPEG images from a PDF datasheet (stdlib only).

Many vendor PDFs (e.g. TP-LINK service.tp-link.com.cn/download/pdf/<id>.pdf) embed
product photos as DCTDecode streams. This script dumps them so they can be used as
reference photos for front-view measurement.

Usage:
  python extract_pdf_images.py <file.pdf> <out_dir> [--min-bytes 20000]
"""
import argparse, os, sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("out_dir")
    ap.add_argument("--min-bytes", type=int, default=20000)
    ap.add_argument("--keep-all", action="store_true", help="keep small images too")
    a = ap.parse_args()
    data = open(a.pdf, "rb").read()
    os.makedirs(a.out_dir, exist_ok=True)
    base = os.path.splitext(os.path.basename(a.pdf))[0]
    n = saved = 0
    i = 0
    while True:
        s = data.find(b"\xff\xd8\xff", i)
        if s < 0:
            break
        e = data.find(b"\xff\xd9", s)
        if e < 0:
            break
        blob = data[s:e + 2]
        n += 1
        if len(blob) >= (0 if a.keep_all else a.min_bytes):
            fn = os.path.join(a.out_dir, "%s_img%02d.jpg" % (base, n))
            open(fn, "wb").write(blob)
            saved += 1
            size = ""
            try:
                from PIL import Image
                with Image.open(fn) as im:
                    size = "%dx%d" % im.size
            except Exception:
                pass
            print("saved %s  %d bytes  %s" % (fn, len(blob), size))
        i = e + 2
    print("done: %d JPEG streams found, %d saved" % (n, saved))


if __name__ == "__main__":
    main()
