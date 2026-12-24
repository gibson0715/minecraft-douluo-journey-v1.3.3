# -*- coding: utf-8 -*-
import sys

path = sys.argv[1]
s = open(path, encoding='utf-8', errors='replace').read()
kws = sys.argv[2:]
for kw in kws:
    i = s.find(kw)
    if i >= 0:
        print('-----', kw)
        print(s[i:i + 2400])
    else:
        print('----- NOT FOUND', kw)