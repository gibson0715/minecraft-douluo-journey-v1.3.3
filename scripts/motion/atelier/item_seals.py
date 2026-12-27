"""Original 64 px hotbar seals for the six missing 1.4.1 skill slots."""
from hashlib import sha256
from io import BytesIO
import json
from zipfile import ZipFile

from PIL import Image, ImageDraw


SNOW = 'assets/minecraft/models/item/snowball.json'
GENERATED = 'assets/minecraft/models/item/_generated_.json'
BROKEN_GENERATED = 'd6a91f029feb6caebd46476749210ef4ffc692166fa3c62f275677ff5d0b8a93'

# Enamel, rim, highlight. These are slot colours, independent of ring age.
PALETTES = {
    5: ('10433f', '168578', '73f5c8'),
    6: ('60273c', 'ca405a', 'ffb281'),
    7: ('3d215d', '8351b9', 'f4b8ff'),
    8: ('0e395f', '1975b1', 'a1f2ff'),
    9: ('602213', 'c7561c', 'ffcc68'),
    10: ('392819', 'ba8534', 'fff8b0'),
}

# Hand-cut numerals on a four-texel grid so the counters stay open at 16 px.
DIGITS = {
    5: [(20,16),(44,16),(42,22),(27,22),(27,28),(38,28),(44,34),
        (44,42),(38,48),(21,48),(19,42),(35,42),(37,40),(37,36),
        (35,34),(20,34)],
    6: [(28,16),(43,16),(41,22),(31,22),(27,26),(27,28),(38,28),
        (44,34),(44,42),(38,48),(26,48),(20,42),(20,24)],
    7: [(18,16),(46,16),(46,22),(35,40),(35,48),(26,48),(26,42),
        (38,22),(24,22),(23,26),(18,26)],
    8: [(26,16),(38,16),(44,22),(44,28),(40,32),(44,36),(44,42),
        (38,48),(26,48),(20,42),(20,36),(24,32),(20,28),(20,22)],
    9: [(26,16),(38,16),(44,22),(44,40),(36,48),(21,48),(23,42),
        (33,42),(37,38),(37,36),(26,36),(20,30),(20,22)],
    1: [(12,22),(19,16),(24,16),(24,42),(28,42),(28,48),(12,48),
        (12,42),(17,42),(17,25),(12,28)],
    0: [(37,16),(46,16),(52,22),(52,42),(46,48),(37,48),(31,42),(31,22)],
}
COUNTERS = {
    6: [(27,34,37,42)],
    8: [(27,22,37,29),(27,35,37,42)],
    9: [(27,22,37,30)],
    0: [(38,22,45,42)],
}


def seal(slot):
    """Draw a small cut-metal badge. No fonts, emissive maps or source images."""
    deep, mid, pale = PALETTES[slot]
    image = Image.new('RGBA', (64,64))
    d = ImageDraw.Draw(image)
    ink, bronze, gold, light = '281a19', '865031', 'daa45d', 'ffe7a2'

    def polygon(points, colour):
        d.polygon(points, fill='#'+colour)

    def facet(inset, colour):
        lo, hi, edge = 4+inset, 59-inset, 21+inset//2
        polygon([(lo,edge),(edge,lo),(63-edge,lo),(hi,edge),
                 (hi,63-edge),(63-edge,hi),(edge,hi),(lo,63-edge)], colour)

    for inset, colour in [(0,ink),(2,bronze),(3,gold),(6,ink),(8,mid),(10,deep)]:
        facet(inset,colour)
    for right in [False,True]:
        def side(points, colour):
            polygon([(63-x if right else x,y) for x,y in points],colour)
        side([(7,23),(22,7),(31,7),(24,10),(10,24)],light)
        side([(8,40),(23,56),(30,56),(24,53),(11,40)],bronze)
        side([(2,31),(9,23),(15,31),(9,40)],ink)
        side([(5,31),(9,26),(12,31),(9,37)],gold)
        side([(5,31),(9,26),(9,31)],light)
        side([(15,22),(23,14),(27,14),(19,22)],mid)
        if slot in (7,10):
            side([(0,10),(18,16),(9,26),(2,21)],ink)
            side([(3,14),(14,17),(10,22)],gold)
            side([(3,14),(14,17),(11,19)],light)
        if slot == 10:
            side([(1,50),(6,38),(17,49),(9,49),(4,54)],ink)
            side([(4,49),(7,42),(13,48),(8,47)],gold)
    for cy in (8,55):
        polygon([(20,cy),(32,cy-8),(43,cy),(32,cy+8)],ink)
        polygon([(23,cy),(32,cy-6),(40,cy),(32,cy+6)],gold)
        polygon([(26,cy),(32,cy-4),(38,cy),(32,cy+4)],mid)
        polygon([(26,cy),(32,cy-4),(35,cy-2),(31,cy)],pale)
    numbers = (1,0) if slot == 10 else (slot,)
    for number in numbers:
        path = DIGITS[number]
        d.line(path+[path[0]], fill='#171124', width=6, joint='curve')
    for number in numbers:
        path = DIGITS[number]
        polygon(path,'fff2c7')
        # Crisp upper cuts and brass undersides survive GUI scale changes
        # without a halo around the transparent silhouette.
        for (x,y),(u,v) in zip(path,path[1:]+path[:1]):
            if y == v:
                colour = '#fffef4' if x < u else '#d79b57'
                d.line((x,y,u,v),fill=colour,width=2)
        for left,top,right,bottom in COUNTERS.get(number,()):
            d.rectangle((left,top,right,bottom), fill='#'+deep)
            d.line((left,top-1,right,top-1), fill='#d79b57')
            d.line((left,bottom+1,right,bottom+1), fill='#fffef4')
    buf = BytesIO()
    image.save(buf, 'PNG', compress_level=9)
    return buf.getvalue()


def extend_items(lib, gameplay, output):
    """Merge only a compatible, increasing custom_model_data dispatch table."""
    excalibur = gameplay.with_name('Excalibur_V1.20.zip')
    if output.resolve() in (gameplay.resolve(), excalibur.resolve()):
        raise ValueError('Use a separate overlay output path')
    with ZipFile(gameplay) as src:
        tree = json.loads(src.read(SNOW))
        original = set(src.namelist())
    rows = tree['overrides']
    ids = [row['predicate'].get('custom_model_data') for row in rows]
    if (any(type(n) is not int or len(row['predicate'])!=1 for n,row in zip(ids,rows))
            or ids != sorted(set(ids)) or any(3005 <= n <= 3010 for n in ids)
            or not set(range(3001,3005)).issubset(ids)):
        raise ValueError('Unexpected snowball dispatch, review upstream changes before merging')
    offset = ids.index(3004)+1
    added = []
    for slot in range(5,11):
        model = f'assets/douluo/models/item/skill_{slot}.json'
        icon = f'assets/douluo/textures/item/skill_{slot}.png'
        if model in original or icon in original:
            raise ValueError(f'Skill {slot} already has an upstream resource')
        name = f'douluo:item/skill_{slot}'
        lib.write(model,{'parent':'minecraft:item/generated','textures':{'layer0':name}})
        lib.write(icon,seal(slot))
        added.append({'predicate':{'custom_model_data':3000+slot},'model':name})
    # Minecraft 1.20.1 uses >=, so preserve the old result for every unassigned
    # value above 3010 too. A future upstream 3011 takes precedence.
    if 3011 not in ids:
        added.append({**rows[offset-1],'predicate':{'custom_model_data':3011}})
    rows[offset:offset] = added
    lib.write(SNOW,tree)

    # The model scan visits this file even without any parent referring to it.
    # Mask only the exact malformed auxiliary entry from the public distribution.
    if excalibur.is_file():
        with ZipFile(excalibur) as src:
            if GENERATED in src.namelist() and sha256(src.read(GENERATED)).hexdigest()==BROKEN_GENERATED:
                lib.write(GENERATED,{'parent':'minecraft:item/generated'})
