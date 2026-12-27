scoreboard players add @s dl_gold 80
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚的结晶，锻造与炼药的高级材料","italic":false,"color":"gray"}']}} 6
give @s minecraft:snowball{CustomModelData:2218,display:{Name:'{"text":"魂骨碎片","italic":false,"color":"gold"}',Lore:['{"text":"五枚可在唐门工坊锻造为百年魂骨匣","italic":false,"color":"gray"}']}} 4
give @s minecraft:snowball{CustomModelData:2431,display:{Name:'{"text":"千年魂骨匣","italic":false,"color":"gold"}',Lore:['{"text":"右键开启：随机获得一块千年年份六部位魂骨","italic":false,"color":"gray"}']}} 1
give @s minecraft:snowball{CustomModelData:2310,display:{Name:'{"text":"唐门绝学·紫极魔瞳","italic":false,"color":"dark_purple"}',Lore:['{"text":"右键研习：永久气运 +1.0，并常驻夜视","italic":false,"color":"gray"}']}} 1
give @s minecraft:snowball{CustomModelData:2331,display:{Name:'{"text":"仙草·八角玄冰草","italic":false,"color":"aqua"}',Lore:['{"text":"首次炼化：永久护甲 +1","italic":false,"color":"gray"}']}} 1
playsound douluo:true_body master @s ~ ~ ~ 0.7 1.2
particle minecraft:totem_of_undying ~ ~1 ~ 1.2 1.4 1.2 0.15 60
tellraw @s {"text":"◈ 唐门试炼通过！获得 80 金魂币、6 魂环结晶、4 魂骨碎片、千年魂骨匣 ×1、绝学《紫极魔瞳》、仙草·八角玄冰草 ×1。","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"按 ","color":"yellow","bold":false,"italic":false,"extra":[{"keybind":"key.douluoui.panel"},{"text":" → 魂骨 可查看并吸收魂骨匣开出的魂骨；按 "},{"keybind":"key.douluoui.panel"},{"text":" → 工坊 可锻造与炼药。"}]}
title @s title {"text":"试 炼 通 过","color":"gold","bold":true}
title @s subtitle {"text":"唐门工坊与魂骨系统已开放","color":"yellow"}
title @s times 8 40 12
