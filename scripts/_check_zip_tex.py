# -*- coding: utf-8 -*-
import zipfile, hashlib, pathlib, io
from PIL import Image
zp = r'D:\Program Files (x86)\mcAppData\profiles\斗罗大陆\resourcepacks\Douluo_Gameplay.zip'
folder = pathlib.Path(r'D:\Users\32088\桌面\mc\work_gameplay\resourcepack\Douluo_Gameplay')
z = zipfile.ZipFile(zp)
mism = []
alln = [n for n in z.namelist() if n.endswith('.png')]
for n in alln:
    fp = folder / n.replace('/', '\\')
    if fp.exists():
        if hashlib.md5(fp.read_bytes()).hexdigest() != hashlib.md5(z.read(n)).hexdigest():
            mism.append(n)
print('png count', len(alln), 'mismatch', len(mism), mism[:10])
for name in ['wuhun_6', 'boss_bi_dong', 'npc_bi_dong']:
    n = f'assets/douluo/textures/item/{name}.png'
    im = Image.open(io.BytesIO(z.read(n))).convert('RGB')
    w, h = im.size
    px = list(im.getdata())
    avg = tuple(sum(c[i] for c in px) // len(px) for i in range(3))
    # dominant hue buckets
    purple = sum(1 for r, g, b in px if r > 60 and b > 80 and b > g + 30 and r > g)
    gold = sum(1 for r, g, b in px if r > 130 and g > 100 and b < 110 and r > b + 40)
    print(name, im.size, 'avg', avg, 'purple%', round(100 * purple / len(px), 1), 'gold%', round(100 * gold / len(px), 1))