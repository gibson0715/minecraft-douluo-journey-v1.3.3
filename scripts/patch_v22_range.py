# -*- coding: utf-8 -*-
"""v22：统一加长 64 个魂技（w*_s*）的攻击距离。
规则（逐行）：
  * 行内出现 positioned ^ ^ ^F：前方偏移 F × 1.75（上限 24 格），同时该行 distance=..D 半径 × 1.5；
  * 行内没有前方偏移：distance=..D 半径 × 1.8 + 0.5（D≥3 时），上限 30 格。
只改选择器距离与前向偏移，不改伤害数值、药水效果、粒子数量。原文件备份到 backup/skills_pre_v22。
"""
import os
import re
import shutil

BASE = r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay\skills"
BAK = r"D:\Users\32088\桌面\mc\work_gameplay\backup\skills_pre_v22"
os.makedirs(BAK, exist_ok=True)

DIST_RE = re.compile(r"distance=\.\.([0-9]+(?:\.[0-9]+)?)")
FWD_RE = re.compile(r"positioned \^ \^ \^([0-9]+(?:\.[0-9]+)?)")


def fmt(x):
    x = round(x, 1)
    if abs(x - round(x)) < 1e-6:
        return str(int(round(x)))
    return ("%.1f" % x).rstrip("0").rstrip(".")


changed_files = 0
total_dist = 0
total_fwd = 0
report = []
for fn in sorted(os.listdir(BASE)):
    if not re.match(r"w\d+_s\d\.mcfunction$", fn):
        continue
    p = os.path.join(BASE, fn)
    orig = open(p, encoding="utf-8").read()
    if not os.path.exists(os.path.join(BAK, fn)):
        shutil.copy2(p, os.path.join(BAK, fn))
    out_lines = []
    cnt = [0, 0]
    for line in orig.splitlines():
        has_fwd = "positioned ^ ^ ^" in line

        def rd(m):
            d = float(m.group(1))
            nd = d * 1.5 if has_fwd else d * 1.8 + (0.5 if d >= 3 else 0.0)
            nd = min(nd, 30.0)
            cnt[0] += 1
            return "distance=.." + fmt(nd)

        new = DIST_RE.sub(rd, line)
        if has_fwd:
            def rf(m):
                f = float(m.group(1))
                nf = min(f * 1.75, 24.0)
                cnt[1] += 1
                return "positioned ^ ^ ^" + fmt(nf)
            new = FWD_RE.sub(rf, new)
        out_lines.append(new)
    n_d, n_f = cnt
    new_txt = "\n".join(out_lines) + ("\n" if orig.endswith("\n") else "")
    if new_txt != orig:
        open(p, "w", encoding="utf-8", newline="\n").write(new_txt)
        changed_files += 1
    total_dist += n_d
    total_fwd += n_f
    report.append((fn, n_d, n_f))

print("files changed:", changed_files, "dist edits:", total_dist, "fwd edits:", total_fwd)
print("zero-edit files:", [r[0] for r in report if r[1] == 0])
# 对照示例
for sample in ["w6_s1.mcfunction", "w1_s1.mcfunction"]:
    print("== after:", sample)
    for l in open(os.path.join(BASE, sample), encoding="utf-8").read().splitlines():
        if "damage" in l or "distance=.." in l:
            print("   ...", l[-130:])