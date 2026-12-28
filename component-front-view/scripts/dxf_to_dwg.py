# -*- coding: utf-8 -*-
"""Convert a DXF to DWG on Windows using an installed converter.

Priority:
  1) ODA File Converter (ODAFileConverter.exe) - if installed
  2) AutoCAD core console (accoreconsole.exe, AutoCAD 2016+) - SAVEAS <version>
  3) ZWCAD / GstarCAD command line is NOT auto-detected (use ODA or AutoCAD)

Usage:
  python dxf_to_dwg.py <in.dxf> [--out out.dwg] [--version 2013] [--engine auto|oda|acad]
Prints the detected engine and the written DWG path. Exits 2 when no converter is found.

Notes:
  - accoreconsole writes an ASCII .scr with CRLF; file paths inside the script use forward slashes.
  - DWG header check: R2013 -> AC1027, R2010 -> AC1024, R2007 -> AC1021, R2004 -> AC1018, R2000 -> AC1015.
"""
import argparse, os, shutil, subprocess, sys, tempfile

ACAD_VER = {"2013": "AC1027", "2010": "AC1024", "2007": "AC1021", "2004": "AC1018", "2000": "AC1015", "2018": "AC1032"}
ACAD_SAVEAS = {"2013": "2013", "2010": "2010", "2007": "2007", "2004": "2004", "2000": "2000", "2018": "2018"}


def find_oda():
    cands = []
    env = os.environ.get("ODA_FILE_CONVERTER")
    if env:
        cands.append(env)
    for base in (r"C:\Program Files\ODA", r"C:\Program Files (x86)\ODA"):
        if os.path.isdir(base):
            for root, dirs, files in os.walk(base):
                if "ODAFileConverter.exe" in files:
                    cands.append(os.path.join(root, "ODAFileConverter.exe"))
    for c in cands:
        if os.path.isfile(c):
            return c
    return None


def find_accoreconsole():
    roots = [r"C:\Program Files\Autodesk", r"C:\Program Files (x86)\Autodesk"]
    found = []
    for r in roots:
        if not os.path.isdir(r):
            continue
        for name in os.listdir(r):
            exe = os.path.join(r, name, "accoreconsole.exe")
            if os.path.isfile(exe):
                found.append(exe)
    # newest first
    found.sort(reverse=True)
    return found[0] if found else None


def convert_oda(exe, dxf, dwg, version):
    tmp_in = tempfile.mkdtemp(prefix="oda_in_")
    tmp_out = tempfile.mkdtemp(prefix="oda_out_")
    try:
        shutil.copyfile(dxf, os.path.join(tmp_in, os.path.basename(dxf)))
        # ODAFileConverter <in_dir> <out_dir> <out_ver> <out_type> <recurse> <audit> <filter>
        ver = {"2013": "AC1027", "2010": "AC1024", "2007": "AC1021", "2004": "AC1018", "2000": "AC1015", "2018": "AC1032"}[version]
        subprocess.run([exe, tmp_in, tmp_out, ver, "DWG", "0", "1", "*.DXF"], check=True, timeout=180)
        out = os.path.join(tmp_out, os.path.splitext(os.path.basename(dxf))[0] + ".dwg")
        if not os.path.isfile(out):
            return False, "ODA produced no dwg"
        shutil.copyfile(out, dwg)
        return True, "ODA File Converter"
    finally:
        shutil.rmtree(tmp_in, ignore_errors=True)
        shutil.rmtree(tmp_out, ignore_errors=True)


def convert_acad(exe, dxf, dwg, version):
    work = tempfile.mkdtemp(prefix="acad_conv_")
    try:
        in_dxf = os.path.join(work, "in.dxf")
        out_dwg = os.path.join(work, "out.dwg")
        shutil.copyfile(dxf, in_dxf)
        crlf = chr(13) + chr(10)
        fwd = out_dwg.replace(os.sep, "/")
        scr = os.path.join(work, "conv.scr")
        with open(scr, "w", newline="") as f:
            f.write(crlf.join(["FILEDIA", "0", "_.SAVEAS", ACAD_SAVEAS.get(version, "2013"), fwd, "_QUIT", ""]))
        subprocess.run([exe, "/i", in_dxf, "/s", scr, "/l", "en-US"], check=False, timeout=240,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if not os.path.isfile(out_dwg):
            return False, "accoreconsole produced no dwg (license/startup issue?)"
        shutil.copyfile(out_dwg, dwg)
        return True, "AutoCAD core console (accoreconsole)"
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dxf")
    ap.add_argument("--out", default="")
    ap.add_argument("--version", default="2013", choices=list(ACAD_VER.keys()))
    ap.add_argument("--engine", default="auto", choices=["auto", "oda", "acad"])
    a = ap.parse_args()
    dxf = os.path.abspath(a.dxf)
    dwg = os.path.abspath(a.out) if a.out else os.path.splitext(dxf)[0] + ".dwg"
    if not os.path.isfile(dxf):
        sys.exit("DXF not found: " + dxf)

    oda = find_oda() if a.engine in ("auto", "oda") else None
    acad = find_accoreconsole() if a.engine in ("auto", "acad") else None
    if a.engine == "oda" and not oda:
        sys.exit("ODAFileConverter.exe not found")
    if a.engine == "acad" and not acad:
        sys.exit("accoreconsole.exe not found (AutoCAD 2016+ required)")

    ok, msg = False, ""
    if oda:
        ok, msg = convert_oda(oda, dxf, dwg, a.version)
    if not ok and acad:
        ok, msg = convert_acad(acad, dxf, dwg, a.version)
    if not ok:
        sys.exit("DWG conversion failed: no usable converter (install ODA File Converter or AutoCAD 2016+). " + msg)

    with open(dwg, "rb") as f:
        head = f.read(6).decode("ascii", "replace")
    exp = ACAD_VER[a.version]
    print("engine :", msg)
    print("output :", dwg, os.path.getsize(dwg), "bytes", "header", head, "(expected %s)" % exp)
    if head != exp:
        print("WARNING: header mismatch", file=sys.stderr)


if __name__ == "__main__":
    main()
