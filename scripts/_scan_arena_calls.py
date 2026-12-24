# -*- coding: utf-8 -*-
import pathlib
root = pathlib.Path(r'D:\Program Files (x86)\mcAppData\profiles\斗罗大陆\saves\斗罗大陆\datapacks\douluo_gameplay\data\douluo\functions')
names = ['arena_spawn_dispatch', 'arena_spawn_attempt', 'spawn_bi_dong', 'arena_enter_bi_dong', 'arena_retry', 'do_bi_dong', 'use_bi_dong', 'arena_reset', 'arena_arm_dispatch', 'arena_grace_done', 'arena_try_bi_dong']
for n in names:
    print('###', n)
    for f in sorted(root.rglob('*.mcfunction')):
        t = f.read_text(encoding='utf-8', errors='replace')
        for i, line in enumerate(t.splitlines()):
            if n in line and not line.strip().startswith('#'):
                print('   ', str(f.relative_to(root))[:75], i + 1, line.strip()[:120])