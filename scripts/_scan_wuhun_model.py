# -*- coding: utf-8 -*-
import pathlib
root = pathlib.Path(r'D:\Program Files (x86)\mcAppData\profiles\斗罗大陆\saves\斗罗大陆\datapacks\douluo_gameplay\data\douluo\functions')
for kw in ['dl_wuhun_model', 'dl_wuhun_m6', 'dl_wslot_1', 'wuhun_m6', 'dl_ult_vfx']:
    print('###', kw)
    for f in sorted(root.rglob('*.mcfunction')):
        t = f.read_text(encoding='utf-8', errors='replace')
        for i, line in enumerate(t.splitlines()):
            if kw in line:
                print('   ', str(f.relative_to(root))[:85], i + 1, line.strip()[:170])