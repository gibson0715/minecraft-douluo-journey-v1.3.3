import json, os
from PIL import Image

root = r"D:\Users\32088\桌面\mc\work_gameplay\resourcepack\Douluo_Gameplay\assets\douluo"
tex_dir = os.path.join(root, "textures", "item")
model_dir = os.path.join(root, "models", "item")

def recolor(src, dst, fn):
    im = Image.open(os.path.join(tex_dir, src)).convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            px[x, y] = fn(r, g, b, a)
    im.save(os.path.join(tex_dir, dst))
    print("tex", dst)

# 百万年魂骨：赤红化（保留紫色流光）
def crimson(r, g, b, a):
    if (r, g, b) == (176, 112, 255):
        return (255, 90, 210, a)
    return (min(255, int(r * 1.05)), int(g * 0.42), int(b * 0.42), a)

def million_box(r, g, b, a):
    if r > 200 and g > 120:
        return (255, 86, 86, a)
    if g > b and r > 150:
        return (min(255, r), int(g * 0.55), int(b * 0.55), a)
    return (min(255, int(r * 1.35)), int(g * 0.5), int(b * 0.5), a)

def random_box(r, g, b, a):
    # 未定品阶魂骨匣：星辉紫蓝
    return (min(255, int(r * 0.9) + 40), int(g * 0.62) + 10, min(255, int(b * 1.25) + 30), a)

for part in range(6):
    src = f"soulbone_{part}_4.png"
    dst = f"soulbone_{part}_5.png"
    recolor(src, dst, crimson)
    with open(os.path.join(model_dir, f"soulbone_{part}_5.json"), "w", encoding="utf-8") as f:
        json.dump({"parent": "minecraft:item/generated", "textures": {"layer0": f"douluo:item/soulbone_{part}_5"}}, f, separators=(",", ":"))

recolor("bonebox_4.png", "bonebox_5.png", million_box)
recolor("bonebox_1.png", "bonebox_random.png", random_box)
for name in ("bonebox_5", "bonebox_random"):
    with open(os.path.join(model_dir, name + ".json"), "w", encoding="utf-8") as f:
        json.dump({"parent": "minecraft:item/generated", "textures": {"layer0": f"douluo:item/{name}"}}, f, separators=(",", ":"))

# snowball.json overrides
sp = r"D:\Users\32088\桌面\mc\work_gameplay\resourcepack\Douluo_Gameplay\assets\minecraft\models\item\snowball.json"
data = json.load(open(sp, encoding="utf-8"))
ov = [o for o in data["overrides"] if o["predicate"]["custom_model_data"] not in range(2231, 2244)]
cmds = {o["predicate"]["custom_model_data"] for o in ov}
for part in range(6):
    c = 2424 + part
    if c not in cmds:
        ov.append({"predicate": {"custom_model_data": c}, "model": f"douluo:item/soulbone_{part}_5"})
for c, m in ((2434, "douluo:item/bonebox_5"), (2435, "douluo:item/bonebox_random")):
    if c not in cmds:
        ov.append({"predicate": {"custom_model_data": c}, "model": m})
ov.sort(key=lambda o: o["predicate"]["custom_model_data"])
data["overrides"] = ov
with open(sp, "w", encoding="utf-8") as f:
    json.dump(data, f, separators=(",", ":"))
print("overrides", len(ov), "has 2424..2429", all(any(o["predicate"]["custom_model_data"] == c for o in ov) for c in list(range(2424, 2430)) + [2434, 2435]), "removed tokens", not any(o["predicate"]["custom_model_data"] in range(2231, 2244) for o in ov))
