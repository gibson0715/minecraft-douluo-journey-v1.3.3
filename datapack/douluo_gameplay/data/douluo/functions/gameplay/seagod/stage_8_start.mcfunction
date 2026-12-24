tag @s add dl_sg_t8
tag @s remove dl_sg_t8_wait
tag @s remove dl_sg_t8_ready
tag @s remove dl_sg_t8_spawned
execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_t8_boss]
execute as @s at @s in douluo:seagod_realm run tp @s 0.5 -19 48.5 180 0
title @s title {"text":"第八考 · 九环·全魂骨·复活陪伴者","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"时限五年 · 斩杀深海魔鲸王 · 复活小舞","color":"gold","italic":false}
title @s times 8 55 16
tellraw @s {"text":"【第八考·九环·全魂骨·复活陪伴者】将武魂修炼至九环、融合魂骨，复活陪伴考核者小舞，并斩杀深海魔鲸王。","color":"aqua","italic":false}
execute unless score @s dl_rings matches 9.. run tellraw @s {"text":"你当前魂环数不足九环，请先修成九环后再继续第八考。","color":"yellow","italic":false}
execute unless score @s dl_bone matches 1.. run tellraw @s {"text":"你尚未融合魂骨，请先锻造并右键融合一块魂骨（第五/七/八考奖励含魂骨碎片）。","color":"yellow","italic":false}
execute if score @s dl_rings matches 9.. if score @s dl_bone matches 1.. run function douluo:gameplay/seagod/t8_ready
execute unless entity @s[tag=dl_sg_t8_ready] run tag @s add dl_sg_t8_wait
