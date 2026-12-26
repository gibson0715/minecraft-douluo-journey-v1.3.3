function douluo:gameplay/god/ensure_realm
tag @s remove dl_gt_jiucai_boss_spawned
execute in douluo:god_realm run kill @e[type=!minecraft:player,tag=dl_gt_boss]
execute in douluo:god_realm run tp @s 0.5 -20.0 -45.5 180 0
tellraw @s {"text":"【九彩莲台】已返回试炼场，当前进度已保留。","color":"gold","italic":false}
