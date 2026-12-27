# Do not start a fresh encounter while the ground is still under construction.
execute unless score #tm_built dl_tm_built matches 1 unless score #tm_build dl_tmp matches 1.. run function douluo:gameplay/tangmen/build_all
execute unless score #tm_built dl_tm_built matches 1 run tellraw @s {"text":"秘境尚在凝聚，请稍后再试。","color":"yellow"}
execute unless score #tm_built dl_tm_built matches 1 run return 0
tag @s remove dl_tm_defeated
scoreboard players set @s dl_tm_fight 1
tag @s add dl_nofly
execute if score @s dl_tm_story matches 1..2 run scoreboard players set @s dl_tm_story 2
execute in douluo:tangmen_realm run tp @s -45.5 -16.0 -56.5 90 0
execute in douluo:tangmen_realm positioned -56 -16 -56 unless entity @e[tag=dl_boss_tangmen_trial,distance=..128] run function douluo:gameplay/tangmen/spawn_trial_boss
effect give @s minecraft:resistance 3 4 true
title @s title {"text":"唐 门 试 炼","color":"gold","bold":true}
title @s subtitle {"text":"击败守关者·机关傀「墨问」","color":"yellow"}
title @s times 6 40 12
playsound minecraft:block.anvil.land master @s ~ ~ ~ 1.0 0.8
tellraw @s {"text":"守碑人抬手结印，试炼场入口轰然开启——","color":"gold","bold":false,"italic":false}
