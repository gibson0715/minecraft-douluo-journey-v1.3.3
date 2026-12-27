tag @s add dl_sg_active
tag @s add dl_sg_fresh
tag @s add dl_sg_t8
tag @s remove dl_sg_t8_wait
tag @s remove dl_sg_t8_ready
tag @s remove dl_sg_t8_spawned
scoreboard players set @s dl_seagod_p 0
execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_t8_boss,distance=..50]
execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_lamp_mob,distance=..50]
function douluo:gameplay/seagod/t8_lamps
execute as @s at @s in douluo:seagod_realm run tp @s -142.5 -20.0 60.5 180.0 0
title @s title {"text":"第八考 · 九环·全魂骨·复活陪伴者","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"第八岛 · 点亮三盏海神魂灯 · 斩杀深海魔鲸王幻影","color":"gold","italic":false}
title @s times 8 55 16
tellraw @s {"text":"【第八考·九环·全魂骨·复活陪伴者】第八岛。先击败盘踞三盏海神魂灯的噬灯魂卫，以九环与魂骨点亮魂灯，再斩杀深海魔鲸王幻影，复活陪伴者小舞。","color":"aqua","italic":false}
execute unless score @s dl_rings matches 9.. run tellraw @s {"text":"你当前魂环数不足九环，请先修成九环后再继续第八考。","color":"yellow","italic":false}
execute unless score @s dl_bone matches 1.. run tellraw @s {"text":"你尚未融合魂骨，请先锻造并右键融合一块魂骨（第四、第五考奖励含魂骨碎片）。","color":"yellow","italic":false}
execute unless entity @s[tag=dl_sg_t8_ready] run tag @s add dl_sg_t8_wait
