# -*- coding: utf-8 -*-
import re

src = open(r'D:\Users\32088\桌面\mc\work_uimod\src\main\java\com\douluo\ui\BossSkillManager.java', encoding='utf-8').read()
lines = src.splitlines()
starts = [i for i, l in enumerate(lines) if 'new SkillDef(' in l]
print('total skills', len(starts))
for k, i in enumerate(starts):
    j = starts[k + 1] if k + 1 < len(starts) else i + 200
    seg = '\n'.join(lines[i:j])
    m = re.search(r'new SkillDef\("([^"]+)",\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+),\s*(true|false)', seg)
    name, cd, total, rmin, rmax, enr = m.groups()
    hits = re.findall(r'c\.(hitCircle|hitSector|hitLine|selfBuff)\(([^;]*)', seg)
    hs = []
    for h, args in hits[:3]:
        hs.append(f"{h}({args.strip()[:70]})")
    snds = sorted(set(re.findall(r'c\.snd\("([^"]+)"', seg)))
    print(f"{name}|cd{cd}|t{total}|r{rmin}-{rmax}|enr={enr}|{' + '.join(hs)}|snd:{','.join(snds[:3])}")