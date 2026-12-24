# v27 右键魂环：读出年份/兽种 → 备份整枚魂环 NBT → 收掉投射物 → 走吸收校验
scoreboard players set #ring_yr dl_tmp 0
scoreboard players set #ring_sp dl_tmp 0
execute store result score #ring_yr dl_tmp run data get entity @e[type=minecraft:snowball,distance=..5,sort=nearest,limit=1] Item.tag.dl_year
execute store result score #ring_sp dl_tmp run data get entity @e[type=minecraft:snowball,distance=..5,sort=nearest,limit=1] Item.tag.dl_sp
data remove storage douluo:tmp ring
data modify storage douluo:tmp ring set from entity @e[type=minecraft:snowball,distance=..5,sort=nearest,limit=1] Item
kill @e[type=minecraft:snowball,distance=..5,sort=nearest,limit=1]
execute if score #cmd dl_tmp matches 2101 run function douluo:gameplay/ring/use_1
execute if score #cmd dl_tmp matches 2102 run function douluo:gameplay/ring/use_2
execute if score #cmd dl_tmp matches 2103 run function douluo:gameplay/ring/use_3
execute if score #cmd dl_tmp matches 2104 run function douluo:gameplay/ring/use_4
execute if score #cmd dl_tmp matches 2105 run function douluo:gameplay/ring/use_5
