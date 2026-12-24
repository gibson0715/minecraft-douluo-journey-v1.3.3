execute unless score @s dl_seagod matches 9 run return 0
advancement grant @s only douluo:gameplay/seagod/trial_9
scoreboard players set @s dl_seagod 10
scoreboard players set @s dl_seagod_affinity 115
function douluo:gameplay/god/ascend_seagod
tag @s add dl_sg_complete
scoreboard players add @s dl_ringyr1 50000
scoreboard players add @s dl_ringyr2 50000
scoreboard players add @s dl_ringyr3 50000
scoreboard players add @s dl_ringyr4 50000
scoreboard players add @s dl_ringyr5 50000
scoreboard players add @s dl_ringyr6 50000
scoreboard players add @s dl_ringyr7 50000
scoreboard players add @s dl_ringyr8 50000
scoreboard players add @s dl_ringyr9 50000
execute as @s at @s in douluo:seagod_realm run tp @s 0.5 -20 8.5 180 0
give @s minecraft:heart_of_the_sea{display:{Name:'{"text":"海神之心","italic":false,"color":"aqua","bold":true}',Lore:['{"text":"海神传承的核心信物 · 重塑七情后凝成","italic":false,"color":"gray"}','{"text":"持有者获得海神神位与永久海神祝福","italic":false,"color":"gray"}']},HideFlags:127} 1
give @s douluo:seagod_helmet{display:{Name:'{"text":"海神神装·海神头冠","italic":false,"color":"aqua","bold":true}'},Enchantments:[{id:"minecraft:protection",lvl:5s},{id:"minecraft:unbreaking",lvl:5s},{id:"minecraft:mending",lvl:1s}],HideFlags:127} 1
give @s douluo:seagod_chestplate{display:{Name:'{"text":"海神神装·海神胸铠","italic":false,"color":"aqua","bold":true}'},Enchantments:[{id:"minecraft:protection",lvl:5s},{id:"minecraft:unbreaking",lvl:5s},{id:"minecraft:mending",lvl:1s}],HideFlags:127} 1
give @s douluo:seagod_leggings{display:{Name:'{"text":"海神神装·海神腿甲","italic":false,"color":"aqua","bold":true}'},Enchantments:[{id:"minecraft:protection",lvl:5s},{id:"minecraft:unbreaking",lvl:5s},{id:"minecraft:mending",lvl:1s}],HideFlags:127} 1
give @s douluo:seagod_boots{display:{Name:'{"text":"海神神装·海神战靴","italic":false,"color":"aqua","bold":true}'},Enchantments:[{id:"minecraft:protection",lvl:5s},{id:"minecraft:unbreaking",lvl:5s},{id:"minecraft:mending",lvl:1s}],HideFlags:127} 1
tag @s add dl_sg_armor_v2
scoreboard players add @s dl_gold 300
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 20
give @s minecraft:snowball{CustomModelData:2218,display:{Name:'{"text":"魂骨碎片","italic":false,"color":"gold"}',Lore:['{"text":"五枚可锻造魂骨：右键融合为魂骨","italic":false,"color":"gray"}']}} 4
execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_mob]
execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_guardian]
execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_bosai]
execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_t4_boss]
execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_t8_boss]
title @s title {"text":"海 神 神 位","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"七情已渡 · 海神之心重塑 · 海神九考圆满","color":"gold","bold":true,"italic":false}
title @s times 12 90 24
playsound douluo:true_body master @a ~ ~ ~ 1.0 0.85
particle minecraft:totem_of_undying 0 -19 8 3 2 3 0.25 160
particle minecraft:glow 0 -19 8 4 2 4 0.2 120
tellraw @a {"text":"【神位传承】七情考验已渡，海神之心重塑——海神九考圆满，新的海神就此诞生！","color":"aqua","bold":true,"italic":false}
tellraw @s {"text":"你继承了海神神位！获得：海神之心、海神神装四件、全部魂环年限 +50,000 年、永久海神祝福（水下呼吸/夜视/力量/抗性），以及 300 金魂币、20 魂环结晶、4 魂骨碎片。","color":"gold","italic":false}
tellraw @s {"text":"（往后可随时回到海神岛向波塞西对话；她仍接受你的切磋挑战。）","color":"gray","italic":false}
tellraw @s {"text":"（若背包已满，溢出的奖励物品会掉落在你脚下，请记得拾取。）","color":"yellow","italic":false}
tag @s remove dl_sg_t9
