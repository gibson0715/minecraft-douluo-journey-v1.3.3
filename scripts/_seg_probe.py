# -*- coding: utf-8 -*-
import glob, os, sys

d = r'D:\Users\32088\桌面\mc\work_gameplay\server_test'
files = sorted(glob.glob(os.path.join(d, 'probe_v26*.log')), key=os.path.getmtime)
for f in files:
    print(os.path.basename(f), os.path.getsize(f))
target = files[-1]
print('LATEST:', target)
s = open(target, encoding='utf-8', errors='replace').read()
kws = sys.argv[1:] or ['@@T3_BEGIN', '@@T5_BEGIN']
for kw in kws:
    i = s.find(kw)
    if i >= 0:
        print('-----', kw)
        print(s[i:i + 2200])