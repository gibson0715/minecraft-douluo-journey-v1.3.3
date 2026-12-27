tag @s add dl_sg_active
tag @s add dl_sg_fresh
tag @s add dl_sg_t5
scoreboard players set @s dl_seagod_p 0
execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_guardian,distance=..50]
execute as @s at @s in douluo:seagod_realm run tp @s 96.5 -20.0 115.5 0.0 0
title @s title {"text":"第五考 · 七圣柱守护者","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"第五岛 · 七圣柱广场 · 依次击败七位守护者","color":"gold","italic":false}
title @s times 8 55 16
tellraw @s {"text":"【第五考·七圣柱守护者】第五岛。七位守护者分别镇守广场周围的七根圣柱，按顺序逐一击败他们。","color":"aqua","italic":false}
execute in douluo:seagod_realm run function douluo:gameplay/seagod/t5_spawn
