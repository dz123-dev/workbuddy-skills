# -*- coding: utf-8 -*-
"""把成品重叠逐一对应到源文件：按「同页 + 两段文字中点相近」判定是否属原图既有"""
import json, sys, math, collections
sys.stdout.reconfigure(encoding="utf-8")


def mid(r):
    return ((r["ox"] + r["ox2"]) / 2.0, (r["oy"] + r["oy2"]) / 2.0)


def compare(srcp, dstp, label, tol=9.0):
    src = json.load(open(srcp, encoding="utf-8"))
    dst = json.load(open(dstp, encoding="utf-8"))
    byp = collections.defaultdict(list)
    for r in src:
        byp[r["page"]].append(mid(r))
    inherited, new = [], []
    for r in dst:
        m = mid(r)
        ok = any(math.hypot(m[0] - s[0], m[1] - s[1]) <= tol for s in byp.get(r["page"], []))
        (inherited if ok else new).append(r)
    print("\n### %s" % label)
    print("  成品重叠 %d 处  =  源图既有 %d  +  新引入 %d" % (len(dst), len(inherited), len(new)))
    k = collections.Counter(r["kind"] for r in new)
    print("  新引入分类: %s" % dict(k))
    if new:
        print("  新引入明细（按深度）:")
        for r in sorted(new, key=lambda x: -x["depth"])[:15]:
            print("    p%-2d %-8s depth=%.2f  %r ↔ %r  @(%.0f,%.0f)"
                  % (r["page"], r["kind"], r["depth"], r["en"], r["other"], r["ox"], r["oy"]))
    return new


if __name__ == "__main__":
    compare("_ovp_gsrc.json", "_ovp_gdst.json", "齿轮箱检修台")
    compare("_ovp_bsrc.json", "_ovp_bdst.json", "齿轮箱轴承退卸机")
