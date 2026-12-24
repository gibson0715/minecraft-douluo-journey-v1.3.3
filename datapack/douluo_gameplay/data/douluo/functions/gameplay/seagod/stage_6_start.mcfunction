tag @s add dl_sg_t6
scoreboard players set @s dl_seagod_t 0
execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_bosai]
execute as @s at @s in douluo:seagod_realm run tp @s -36.5 -19 -35.5 0 0
function douluo:gameplay/seagod/stage_6_boss
title @s title {"text":"第六考 · 坚持一炷香","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"在波塞西的攻击下坚持 60 秒","color":"gold","italic":false}
title @s times 8 55 16
tellraw @s {"text":"【第六考·坚持一炷香】海神斗罗波塞西的投影降临！在她手下坚持 60 秒（一炷香）——不必战胜她，活下来即可通过。","color":"aqua","italic":false}
