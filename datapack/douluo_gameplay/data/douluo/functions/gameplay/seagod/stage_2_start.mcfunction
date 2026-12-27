tag @s add dl_sg_active
tag @s add dl_sg_fresh
tag @s add dl_sg_t2
scoreboard players set @s dl_seagod_p 0
execute positioned 112.5 -20 -114.5 unless entity @e[type=minecraft:dolphin,tag=dl_sg_t2_shark,distance=..3] run summon minecraft:dolphin 112.5 -20 -114.5 {NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,Silent:1b,CustomName:'{"text":"魔魂大白鲨（十万年海魂兽）","italic":false,"color":"aqua","bold":true}',CustomNameVisible:1b,Tags:["dl_sg_t2_shark","dl_sg_mob"]}
execute positioned 96.5 -20 -130.5 unless entity @e[type=minecraft:dolphin,tag=dl_sg_t2_shark,distance=..3] run summon minecraft:dolphin 96.5 -20 -130.5 {NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,Silent:1b,CustomName:'{"text":"魔魂大白鲨·护卫","italic":false,"color":"aqua","bold":true}',CustomNameVisible:1b,Tags:["dl_sg_t2_shark","dl_sg_mob"]}
execute positioned 80.5 -20 -114.5 unless entity @e[type=minecraft:dolphin,tag=dl_sg_t2_shark,distance=..3] run summon minecraft:dolphin 80.5 -20 -114.5 {NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,Silent:1b,CustomName:'{"text":"魔魂大白鲨·护卫","italic":false,"color":"aqua","bold":true}',CustomNameVisible:1b,Tags:["dl_sg_t2_shark","dl_sg_mob"]}
execute as @s at @s in douluo:seagod_realm run tp @s 96.5 -20.0 -90.5 180.0 0
effect give @s minecraft:water_breathing 10 0 true
title @s title {"text":"第二考 · 环形封锁","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"第二岛 · 依次触碰 4 座浮标 · 环游环形海后回到南码头","color":"gold","italic":false}
title @s times 8 55 16
tellraw @s {"text":"【第二考·环形封锁】第二岛。从南码头入水，按 东→北→西→南 依次触碰 4 座浮标，再游回南码头即通过。不可伤害魔魂大白鲨！","color":"aqua","italic":false}
