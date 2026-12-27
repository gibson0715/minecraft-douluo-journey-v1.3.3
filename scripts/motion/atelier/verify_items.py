"""Check the 1.4.1 resource stack and actual give/refund functions without Minecraft."""
import argparse
from contextlib import ExitStack
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
from zipfile import ZipFile

from PIL import Image


def check(condition, message):
    if not condition:
        raise ValueError(message)


def active_files(stack, base, overlay):
    options = (base/'options.txt').read_text('utf8').splitlines()
    names = json.loads(next(v.split(':',1)[1] for v in options if v.startswith('resourcePacks:')))
    paths = [base/'resourcepacks'/s[5:] for s in names if s.startswith('file/')]
    layers = {}
    for path in paths+[overlay]:
        archive = stack.enter_context(ZipFile(path))
        for file in archive.namelist():
            if not file.endswith('/'):
                layers[file] = archive
    return layers


def lookup(tree):
    rows = tree['overrides']
    table = {r['predicate']['custom_model_data']:r['model'] for r in rows}
    check(list(table)==sorted(table) and len(table)==len(rows), 'Repeated or unordered threshold')
    return table


def verify(base, overlay):
    with ExitStack() as stack:
        layers = active_files(stack,base,overlay)
        metadata = {n:z.read(n) for n,z in layers.items() if n.endswith(('.json','.mcmeta'))}
        for name,data in metadata.items():
            try:
                json.loads(data)
            except ValueError as exc:
                raise ValueError(f'{layers[name].filename}: {name}') from exc
        print(f'PASS {len(metadata)} active JSON and mcmeta files')
        target = 'assets/minecraft/models/item/snowball.json'
        with ZipFile(base/'resourcepacks/Douluo_Gameplay.zip') as upstream:
            old = json.loads(upstream.read(target))
        new = json.loads(metadata[target])
        before,after = lookup(old),lookup(new)
        check(len(before)==99, 'Expected the public 1.4.1 snowball table')
        retained = [row for row in new['overrides'] if row['predicate']['custom_model_data'] in before]
        check({**new,'overrides':retained}==old, 'Upstream snowball dispatch changed')
        # Item overrides are thresholds. The selected model is constant between
        # thresholds, so checking every boundary proves the unassigned ranges too.
        for cmd in sorted(set(before)|set(after)|set(range(3001,3012))):
            original = before.get(cmd) or next((v for k,v in reversed(before.items()) if k<=cmd),None)
            expected = f'douluo:item/skill_{cmd-3000}' if 3005<=cmd<=3010 else original
            actual = next((v for k,v in reversed(after.items()) if k<=cmd),None)
            check(actual==expected, f'{cmd} resolved to {actual}, expected {expected}')
            path = 'assets/'+actual.replace(':','/models/')+'.json'
            check(path in metadata,path)
        print(f'PASS {len(before)} original overrides, {len(after)} merged thresholds')
        for size in (64,16):
            images = set()
            for slot in range(1,11):
                key = 'assets/'+after[3000+slot].replace(':','/models/')+'.json'
                texture = json.loads(metadata[key])['textures']['layer0']
                png = 'assets/'+texture.replace(':','/textures/')+'.png'
                with Image.open(BytesIO(layers[png].read(png))) as im:
                    check(im.size==(64,64),png)
                    icon = im.convert('RGBA').resize((size,size),Image.Resampling.NEAREST)
                    check(icon.getchannel('A').getextrema()==(0,255),png)
                    images.add(icon.tobytes())
            check(len(images)==10, f'Duplicate {size}px icon')
        print('PASS 10 distinct RGBA icons at 64px and at nearest-sampled 16px')
    root = Path(__file__).resolve().parents[3]
    items = root/'datapack/douluo_gameplay/data/douluo/functions/gameplay/items'
    for weapon in range(1,17):
        for slot in range(1,11):
            for prefix in ('skill/item','refund/skill'):
                path = items/f'{prefix}_{weapon}_{slot}.mcfunction'
                ids = re.findall(r'minecraft:snowball\{CustomModelData:(\d+)',path.read_text('utf8'))
                check(ids==[str(3000+slot)],str(path))
    print('PASS 160 item grants and 160 refunds')
    print(f'SHA256 {sha256(overlay.read_bytes()).hexdigest()}')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path,help='Public 1.4.1 overrides directory containing options.txt')
    parser.add_argument('overlay',type=Path)
    args = parser.parse_args()
    verify(args.base,args.overlay)
