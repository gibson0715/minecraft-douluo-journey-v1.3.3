tag @s add dl_sg_t2
execute in douluo:seagod_realm run kill @e[type=minecraft:dolphin,tag=dl_sg_sea_beast]
execute in douluo:seagod_realm run summon minecraft:dolphin -46.5 -19 3.5 {NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,Silent:1b,CustomName:'{"text":"魔魂大白鲨（十万年海魂兽）","italic":false,"color":"aqua","bold":true}',CustomNameVisible:1b,Tags:["dl_sg_sea_beast","dl_sg_decor"]}
execute as @s at @s in douluo:seagod_realm run tp @s -62.5 -19 3.5 90 0
effect give @s minecraft:water_breathing 300 0 true
title @s title {"text":"第二考 · 环形封锁","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"穿越环形海 · 不可伤害魔魂大白鲨","color":"gold","italic":false}
title @s times 8 55 16
tellraw @s {"text":"【第二考·环形封锁】在十万年魔魂大白鲨的注视下横渡环形海。不可对它动手，游到对岸码头即可通过。","color":"aqua","italic":false}
