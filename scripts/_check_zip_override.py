# -*- coding: utf-8 -*-
import zipfile, json, sys, re
zp = r'D:\Program Files (x86)\mcAppData\profiles\斗罗大陆\resourcepacks\Douluo_Gameplay.zip'
z = zipfile.ZipFile(zp)
names = z.namelist()
print('entries', len(names))
key = [n for n in names if n.endswith('amethyst_shard.json')]
print(key)
if key:
    j = json.loads(z.read(key[0]).decode('utf-8'))
    ov = j.get('overrides', [])
    print('overrides', len(ov))
    for o in ov:
        p = o['predicate'].get('custom_model_data')
        try:
            p = int(p)
        except Exception:
            p = -1
        if 4000 <= p <= 4020 or 5140 <= p <= 5200 or 5700 <= p <= 5800 or p in (1006, 7001, 7000) or (1000 <= p <= 1020):
            print(p, '->', o['model'])
# also list all models names containing wow / angel / bd
xx = sorted(set(n.split('/')[-1] for n in names if '/models/item/' in n and n.endswith('.json')))
print([x for x in xx if ('bd' in x or 'angel' in x)][:60])
print('zip date', z.getinfo(names[0]).date_time)
# compare with folder
import pathlib, hashlib
folder = pathlib.Path(r'D:\Users\32088\桌面\mc\work_gameplay\resourcepack\Douluo_Gameplay')
mism = []
for n in names:
    if '/models/' in n and n.endswith('.json'):
        fp = folder / n.replace('/', '\\')
        if fp.exists():
            if hashlib.md5(fp.read_bytes()).hexdigest() != hashlib.md5(z.read(n)).hexdigest():
                mism.append(n)
print('model json mismatches vs dev folder:', len(mism), mism[:10])