# Do not start a fresh encounter while the ground is still under construction.
execute unless score #tm_built dl_tm_built matches 1 unless score #tm_build dl_tmp matches 1.. run function douluo:gameplay/tangmen/build_all
execute unless score #tm_built dl_tm_built matches 1 run tellraw @s {"text":"秘境尚在凝聚，请稍后再试。","color":"yellow"}
execute unless score #tm_built dl_tm_built matches 1 run return 0
tag @s remove dl_tm_defeated
scoreboard players set @s dl_tm_fight 2
tag @s add dl_nofly
execute if score @s dl_tm_story matches 3..4 run scoreboard players set @s dl_tm_story 4
execute in douluo:tangmen_realm run tp @s 40.5 -16.0 56.5 -90 0
execute in douluo:tangmen_realm positioned 56 -16 44 unless entity @e[tag=dl_boss_garden_guardian,distance=..128] run function douluo:gameplay/tangmen/spawn_garden_boss
effect give @s minecraft:resistance 3 4 true
title @s title {"text":"冰 火 毒 蛟","color":"aqua","bold":true}
title @s subtitle {"text":"击败药园守护兽","color":"yellow"}
title @s times 6 40 12
playsound minecraft:entity.ravager.roar master @s ~ ~ ~ 1.0 0.9
tellraw @s {"text":"独孤博拂袖退开：“去吧，让它看看唐门的本事。”","color":"gold","bold":false,"italic":false}
