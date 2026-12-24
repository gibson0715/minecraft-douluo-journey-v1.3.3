tag @s add dl_sg_t6
scoreboard players set @s dl_seagod_t 0
scoreboard players set @s dl_seagod_p 0
execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_bosai]
execute as @s at @s in douluo:seagod_realm run tp @s 0.5 -20.0 160.5 180.0 0
function douluo:gameplay/seagod/stage_6_boss
title @s title {"text":"第六考 · 坚持一炷香","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"第六岛 · 在波塞西投影攻击下存活 60 秒 · 善用四圣柱掩体","color":"gold","italic":false}
title @s times 8 55 16
tellraw @s {"text":"【第六考·坚持一炷香】第六岛。海神斗罗波塞西的投影降临！撑过 60 秒（一炷香）即可通过；每 20 秒潮汐合击时，靠近任意一根圣柱残影可减免伤害。","color":"aqua","italic":false}
