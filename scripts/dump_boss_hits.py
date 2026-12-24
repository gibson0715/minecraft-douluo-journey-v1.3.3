# -*- coding: utf-8 -*-
import re

src = open(r'D:\Users\32088\桌面\mc\work_uimod\src\main\java\com\douluo\ui\BossSkillManager.java', encoding='utf-8').read()
lines = src.splitlines()
starts = [i for i, l in enumerate(lines) if 'new SkillDef(' in l]
want = {'魅惑之瞳', '死亡蛛网', '八蛛矛', '碧磷毒雾', '深海吞噬', '修罗真身', '死亡蛛皇·真身', '冰皇震爆', '极冰风暴', '寒冰尾刺', '昊天护体', '海神之光', '潮汐巨浪', '沧海领域', '空间撕裂', '紫极神光', '蓝银囚笼', '月刃回旋', '双月连斩', '血色三连斩', '万骨穿心', '杀神领域', '修罗斩', '乱披风锤法', '骨刺地突'}
for k, i in enumerate(starts):
    j = starts[k + 1] if k + 1 < len(starts) else len(lines)
    seg = '\n'.join(lines[i:j])
    m = re.search(r'new SkillDef\("([^"]+)"', seg)
    name = m.group(1)
    if name not in want:
        continue
    for mm in re.finditer(r'(hitCircle|hitSector|hitLine|selfBuff)\(([^;]{0,200})', seg):
        print(name, '::', mm.group(0).replace('\n', ' ')[:200])