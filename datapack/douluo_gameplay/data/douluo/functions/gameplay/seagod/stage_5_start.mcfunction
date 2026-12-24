tag @s add dl_sg_t5
scoreboard players set @s dl_seagod_p 0
execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_guardian]
title @s title {"text":"第五考 · 七圣柱守护者","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"三十六时辰内 · 依次击败七圣柱守护者","color":"gold","italic":false}
title @s times 8 55 16
tellraw @s {"text":"【第五考·挑战圣柱守护者】七圣柱守护者依次现身。从海马斗罗到海龙斗罗，逐一击败七位封号斗罗。","color":"aqua","italic":false}
execute in douluo:seagod_realm run function douluo:gameplay/seagod/t5_spawn
