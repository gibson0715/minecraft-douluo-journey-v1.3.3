# -*- coding: utf-8 -*-
"""
v27 数据包补丁：魂环年份 / 魂兽属性 / 越级吸收上限
 1) gameplay/load.mcfunction 追加 19 个计分板目标（dl_ringyr1..9 / dl_ringsp1..9 / dl_ring_bonus）
 2) ring/check.mcfunction 重写：读取魂环 NBT 的 dl_year / dl_sp，校验越级吸收上限
 3) ring/overcap.mcfunction 新增：越级吸收拒绝提示
 4) ring/absorb_ok.mcfunction 重写：清除 → 用年份重算档位 → fill_N
 5) ring/fill_1..9.mcfunction 顶部追加：写入 @s dl_ringyrN / dl_ringspN
"""
import io
import os

ROOT = r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay"
RING = os.path.join(ROOT, "ring")
LOAD = os.path.join(ROOT, "load.mcfunction")
SEL = "@e[type=minecraft:snowball,distance=..5,sort=nearest,limit=1]"


def read(p):
    with io.open(p, "r", encoding="utf-8") as f:
        return f.read()


def write(p, s):
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)


# ---------- 1) load.mcfunction ----------
load = read(LOAD)
new_objs = ["dl_ring_bonus"]
for i in range(1, 10):
    new_objs.append("dl_ringyr%d" % i)
for i in range(1, 10):
    new_objs.append("dl_ringsp%d" % i)
missing = [o for o in new_objs if ("scoreboard objectives add %s dummy" % o) not in load]
if missing:
    anchor = "scoreboard objectives add dl_ring1 dummy"
    assert anchor in load, "load.mcfunction 缺少锚点行 dl_ring1"
    add_txt = "\n".join("scoreboard objectives add %s dummy" % o for o in missing)
    load = load.replace(anchor, anchor + "\n# v27 魂环年份 / 来源魂兽 / 加成（与 mod STAT_NAMES 对应）\n" + add_txt, 1)
    write(LOAD, load)
print("load.mcfunction: 新增目标", len(missing), "个 ->", missing)

# ---------- 2) ring/check.mcfunction ----------
check = """# v27 魂环吸收校验：魂力门槛 + 越级吸收上限（第1~3环 ≤9999年，第4~6环 ≤99999年，第7环起不限）
scoreboard players set #ring_yr dl_tmp 0
scoreboard players set #ring_sp dl_tmp 0
execute store result score #ring_yr dl_tmp run data get entity {sel} Item.tag.dl_year
execute store result score #ring_sp dl_tmp run data get entity {sel} Item.tag.dl_sp
scoreboard players operation #need dl_tmp = @s dl_rings
scoreboard players add #need dl_tmp 1
scoreboard players operation #need dl_tmp *= #10 dl_const
scoreboard players operation #slot dl_tmp = @s dl_rings
scoreboard players add #slot dl_tmp 1
execute if score @s dl_power < #need dl_tmp run function douluo:gameplay/ring/too_low
execute if score @s dl_power >= #need dl_tmp if score #slot dl_tmp matches 1..3 if score #ring_yr dl_tmp matches 10000.. run function douluo:gameplay/ring/overcap
execute if score @s dl_power >= #need dl_tmp if score #slot dl_tmp matches 4..6 if score #ring_yr dl_tmp matches 100000.. run function douluo:gameplay/ring/overcap
execute if score @s dl_power >= #need dl_tmp if score #slot dl_tmp matches 1..3 if score #ring_yr dl_tmp matches ..9999 run function douluo:gameplay/ring/absorb_ok
execute if score @s dl_power >= #need dl_tmp if score #slot dl_tmp matches 4..6 if score #ring_yr dl_tmp matches ..99999 run function douluo:gameplay/ring/absorb_ok
execute if score @s dl_power >= #need dl_tmp if score #slot dl_tmp matches 7.. run function douluo:gameplay/ring/absorb_ok
""".format(sel=SEL)
write(os.path.join(RING, "check.mcfunction"), check)

# ---------- 3) ring/overcap.mcfunction ----------
overcap = """# v27 越级吸收拒绝：不消耗魂环、不占魂环位
playsound minecraft:block.beacon.deactivate master @s ~ ~ ~ 0.8 0.6
particle minecraft:smoke ~ ~1 ~ 1.2 1.0 1.2 0.05 40
tellraw @s [{"text":"✖ 越级吸收失败！","italic":false,"color":"red","bold":true},{"text":"第 ","italic":false,"color":"gray"},{"score":{"name":"#slot","objective":"dl_tmp"},"color":"gold"},{"text":" 魂环位最多只能承受 ","italic":false,"color":"gray"},{"text":"9999","italic":false,"color":"yellow"},{"text":" 年的魂环，这枚魂环高达 ","italic":false,"color":"gray"},{"score":{"name":"#ring_yr","objective":"dl_tmp"},"color":"red"},{"text":" 年！请先提升魂力，或换一枚年份更低的魂环。","italic":false,"color":"gray"}]
tellraw @s [{"text":"（吸收上限：第1~3环 ≤9999年 ｜ 第4~6环 ≤99999年 ｜ 第7~9环 不限）","italic":false,"color":"dark_gray"}]
""".replace("9999", "9999")
# 注意：第4~6环被拒时上限是 99999，单独给一条动态提示
overcap = overcap.replace(
    """tellraw @s [{"text":"✖ 越级吸收失败！","italic":false,"color":"red","bold":true},{"text":"第 ","italic":false,"color":"gray"},{"score":{"name":"#slot","objective":"dl_tmp"},"color":"gold"},{"text":" 魂环位最多只能承受 ","italic":false,"color":"gray"},{"text":"9999","italic":false,"color":"yellow"},{"text":" 年的魂环，这枚魂环高达 ","italic":false,"color":"gray"},{"score":{"name":"#ring_yr","objective":"dl_tmp"},"color":"red"},{"text":" 年！请先提升魂力，或换一枚年份更低的魂环。","italic":false,"color":"gray"}]\n""",
    """execute if score #slot dl_tmp matches 1..3 run tellraw @s [{"text":"✖ 越级吸收失败！","italic":false,"color":"red","bold":true},{"text":"第 ","italic":false,"color":"gray"},{"score":{"name":"#slot","objective":"dl_tmp"},"color":"gold"},{"text":" 魂环位最多只能承受 ","italic":false,"color":"gray"},{"text":"9999","italic":false,"color":"yellow"},{"text":" 年的魂环，这枚魂环高达 ","italic":false,"color":"gray"},{"score":{"name":"#ring_yr","objective":"dl_tmp"},"color":"red"},{"text":" 年！请先提升魂力，或换一枚年份更低的魂环。","italic":false,"color":"gray"}]\n"""
    """execute if score #slot dl_tmp matches 4..6 run tellraw @s [{"text":"✖ 越级吸收失败！","italic":false,"color":"red","bold":true},{"text":"第 ","italic":false,"color":"gray"},{"score":{"name":"#slot","objective":"dl_tmp"},"color":"gold"},{"text":" 魂环位最多只能承受 ","italic":false,"color":"gray"},{"text":"99999","italic":false,"color":"yellow"},{"text":" 年的魂环，这枚魂环高达 ","italic":false,"color":"gray"},{"score":{"name":"#ring_yr","objective":"dl_tmp"},"color":"red"},{"text":" 年！只有第 7 魂环起才能吸收十万年魂环。","italic":false,"color":"gray"}]\n"""
)
write(os.path.join(RING, "overcap.mcfunction"), overcap)

# ---------- 4) ring/absorb_ok.mcfunction ----------
lines = ["# v27 吸收成功：先按物品贴图档位清除手中魂环（不破坏原有 5 档兼容）"]
for q in range(1, 6):
    lines.append("execute if score @s dl_tmp_q matches %d run clear @s minecraft:snowball{CustomModelData:%d} 1" % (q, 2100 + q))
lines.append("# v27：若魂环带年份，则用年份重新确定档位（十年/百年/千年/万年/十万年），保证 fill_N 写入的档位与年份一致")
lines.append("execute if score #ring_yr dl_tmp matches 1..99 run scoreboard players set @s dl_tmp_q 1")
lines.append("execute if score #ring_yr dl_tmp matches 100..999 run scoreboard players set @s dl_tmp_q 2")
lines.append("execute if score #ring_yr dl_tmp matches 1000..9999 run scoreboard players set @s dl_tmp_q 3")
lines.append("execute if score #ring_yr dl_tmp matches 10000..99999 run scoreboard players set @s dl_tmp_q 4")
lines.append("execute if score #ring_yr dl_tmp matches 100000.. run scoreboard players set @s dl_tmp_q 5")
lines.append("scoreboard players operation #slot dl_tmp = @s dl_rings")
lines.append("scoreboard players add #slot dl_tmp 1")
for n in range(1, 10):
    lines.append("execute if score #slot dl_tmp matches %d run function douluo:gameplay/ring/fill_%d" % (n, n))
write(os.path.join(RING, "absorb_ok.mcfunction"), "\n".join(lines) + "\n")

# ---------- 5) ring/fill_1..9.mcfunction ----------
for n in range(1, 10):
    p = os.path.join(RING, "fill_%d.mcfunction" % n)
    txt = read(p)
    head = "scoreboard players operation @s dl_ringyr%d = #ring_yr dl_tmp" % n
    if head in txt:
        continue
    prefix = ("# v27 记录魂环年份与来源魂兽（先于 unlock/announced 写入，避免被覆盖）\n"
              "scoreboard players operation @s dl_ringyr%d = #ring_yr dl_tmp\n"
              "scoreboard players operation @s dl_ringsp%d = #ring_sp dl_tmp\n" % (n, n))
    write(p, prefix + txt)
    print("fill_%d 已写入年份/兽种前缀" % n)

print("DONE")