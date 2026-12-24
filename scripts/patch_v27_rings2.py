# -*- coding: utf-8 -*-
"""
v27 数据包补丁（二）：把「魂环年份 / 兽种」的读取与退还接进右键链路
背景：items/rc_ring.mcfunction 原来的流程是「kill 雪球投射物 → 退还一枚通用魂环到背包 → use_N → absorb_ok 里 clear 背包」，
      这样会丢掉魂环物品上的 dl_year / dl_sp 自定义 NBT。
新流程：
  1) rc_ring：先从投射物上读出 dl_year / dl_sp 到 #ring_yr / #ring_sp（dl_tmp），
     并把整枚魂环物品 NBT 存进 storage douluo:tmp ring，再 kill 投射物，不再无条件退还通用环
  2) check / overcap / too_low 失败时调用 ring/return_ring：按 storage 原样把带年份的魂环掉在玩家脚边
  3) absorb_ok 成功时不再 clear 背包，直接按年份重算档位并 fill_N
"""
import io
import os

ROOT = r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay"
RING = os.path.join(ROOT, "ring")
ITEMS = os.path.join(ROOT, "items")
SEL = "@e[type=minecraft:snowball,distance=..5,sort=nearest,limit=1]"


def read(p):
    with io.open(p, "r", encoding="utf-8") as f:
        return f.read()


def write(p, s):
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)


# ---------- 1) items/rc_ring.mcfunction ----------
rc_ring = """# v27 右键魂环：读出年份/兽种 → 备份整枚魂环 NBT → 收掉投射物 → 走吸收校验
scoreboard players set #ring_yr dl_tmp 0
scoreboard players set #ring_sp dl_tmp 0
execute store result score #ring_yr dl_tmp run data get entity {sel} Item.tag.dl_year
execute store result score #ring_sp dl_tmp run data get entity {sel} Item.tag.dl_sp
data remove storage douluo:tmp ring
data modify storage douluo:tmp ring set from entity {sel} Item
kill @e[type=minecraft:snowball,distance=..5,sort=nearest,limit=1]
execute if score #cmd dl_tmp matches 2101 run function douluo:gameplay/ring/use_1
execute if score #cmd dl_tmp matches 2102 run function douluo:gameplay/ring/use_2
execute if score #cmd dl_tmp matches 2103 run function douluo:gameplay/ring/use_3
execute if score #cmd dl_tmp matches 2104 run function douluo:gameplay/ring/use_4
execute if score #cmd dl_tmp matches 2105 run function douluo:gameplay/ring/use_5
""".format(sel=SEL)
write(os.path.join(ITEMS, "rc_ring.mcfunction"), rc_ring)

# ---------- 2) ring/return_ring.mcfunction ----------
return_ring = """# v27 吸收失败（魂力不足 / 越级）：按备份的 NBT 把魂环原样掉在玩家脚边（保留年份、兽种、属性词条）
execute if data storage douluo:tmp ring run summon minecraft:item ~ ~1.2 ~ {Item:{id:"minecraft:snowball",Count:1b},Tags:["dl_ring_return"],PickupDelay:0s}
execute if data storage douluo:tmp ring run data modify entity @e[type=minecraft:item,tag=dl_ring_return,distance=..5,sort=nearest,limit=1] Item set from storage douluo:tmp ring
tag @e[type=minecraft:item,tag=dl_ring_return,distance=..5] remove dl_ring_return
data remove storage douluo:tmp ring
"""
write(os.path.join(RING, "return_ring.mcfunction"), return_ring)

# ---------- 3) too_low：补上退还 ----------
p = os.path.join(RING, "too_low.mcfunction")
txt = read(p)
if "ring/return_ring" not in txt:
    txt = txt.rstrip("\n") + "\nfunction douluo:gameplay/ring/return_ring\n"
    write(p, txt)
    print("too_low.mcfunction 已补 return_ring")

# ---------- 4) overcap：补上退还 ----------
p = os.path.join(RING, "overcap.mcfunction")
txt = read(p)
if "ring/return_ring" not in txt:
    txt = txt.rstrip("\n") + "\nfunction douluo:gameplay/ring/return_ring\n"
    write(p, txt)
    print("overcap.mcfunction 已补 return_ring")

# ---------- 5) absorb_ok：不再 clear 背包；按年份确定档位后写入 ----------
lines = ["# v27 吸收成功：右键时 rc_ring 已收掉投射物并把魂环收进 storage（吸收成功即消耗）",
         "data remove storage douluo:tmp ring",
         "# 用年份重新确定档位（十年/百年/千年/万年/十万年）；旧魂环（无年份）沿用 use_N 设定的 dl_tmp_q",
         "execute if score #ring_yr dl_tmp matches 1..99 run scoreboard players set @s dl_tmp_q 1",
         "execute if score #ring_yr dl_tmp matches 100..999 run scoreboard players set @s dl_tmp_q 2",
         "execute if score #ring_yr dl_tmp matches 1000..9999 run scoreboard players set @s dl_tmp_q 3",
         "execute if score #ring_yr dl_tmp matches 10000..99999 run scoreboard players set @s dl_tmp_q 4",
         "execute if score #ring_yr dl_tmp matches 100000.. run scoreboard players set @s dl_tmp_q 5",
         "scoreboard players operation #slot dl_tmp = @s dl_rings",
         "scoreboard players add #slot dl_tmp 1"]
for n in range(1, 10):
    lines.append("execute if score #slot dl_tmp matches %d run function douluo:gameplay/ring/fill_%d" % (n, n))
write(os.path.join(RING, "absorb_ok.mcfunction"), "\n".join(lines) + "\n")

# ---------- 6) check：不再从世界实体读 NBT（rc_ring 已把投射物收掉并把年份写进 #ring_yr / #ring_sp）----------
check = """# v27 魂环吸收校验：魂力门槛 + 越级吸收上限（第1~3环 ≤9999年，第4~6环 ≤99999年，第7环起不限）
# #ring_yr / #ring_sp 已在 items/rc_ring.mcfunction 里从魂环物品 NBT 读好（无年份的旧魂环为 0）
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
"""
write(os.path.join(RING, "check.mcfunction"), check)

# ---------- 7) use_1..5：未觉醒 / 魂环位已满 时也要把收掉的魂环原样退还 ----------
for n in range(1, 6):
    p = os.path.join(RING, "use_%d.mcfunction" % n)
    txt = read(p)
    if "ring/return_ring" not in txt:
        txt = txt.rstrip("\n") + "\n"
        txt += "execute unless score @s dl_awakened matches 1 run function douluo:gameplay/ring/return_ring\n"
        txt += "execute if score @s dl_awakened matches 1 if score @s dl_rings matches 9.. run function douluo:gameplay/ring/return_ring\n"
        write(p, txt)
        print("use_%d 已补 return_ring" % n)

print("DONE")