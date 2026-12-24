# -*- coding: utf-8 -*-
import sys
from pathlib import Path
st = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test\world\datapacks\douluo_gameplay\data\douluo\functions\gameplay\global\second_tick.mcfunction")
base = st.with_suffix(".mcfunction.base_tm11").read_text(encoding="utf-8").splitlines()
# usage: _bisect_st.py "4-23,67-71"
spec = sys.argv[1]
ranges = []
if spec:
    for part in spec.split(","):
        a, b = part.split("-")
        ranges.append((int(a), int(b)))
out = list(base[0:4])
for a, b in ranges:
    out.extend(base[a:b + 1])
st.write_text("\n".join(out) + "\n", encoding="utf-8")
print("wrote", len(out), "lines; ranges", ranges)