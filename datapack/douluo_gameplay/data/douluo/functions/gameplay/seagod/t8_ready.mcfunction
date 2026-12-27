function douluo:gameplay/seagod/open_round
tag @s remove dl_sg_t8_wait
execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_t8_boss,distance=..50]
execute in douluo:seagod_realm run summon minecraft:elder_guardian -142.5 -20 46.5 {NoAI:1b,Attributes:[{Name:"minecraft:generic.max_health",Base:8000.0d},{Name:"minecraft:generic.attack_damage",Base:16.0d},{Name:"minecraft:generic.movement_speed",Base:0.30d},{Name:"minecraft:generic.follow_range",Base:40.0d}],Health:8000.0f,CustomName:'{"text":"深海魔鲸王·神考幻影","italic":false,"color":"dark_aqua","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,DeathLootTable:"minecraft:empty",Tags:["dl_scene_trial_20","dl_sg_t8_boss","dl_sg_mob","dl_sg_new"]}
tag @s add dl_sg_t8_ready
title @s title {"text":"深海魔鲸王 · 神考幻影","color":"dark_aqua","bold":true,"italic":false}
title @s subtitle {"text":"三盏魂灯已亮 · 击败它，复活陪伴者小舞","color":"light_purple","italic":false}
title @s times 8 55 16
tellraw @s {"text":"【第八考·九环·已融合魂骨·复活陪伴者】三盏海神魂灯同时亮起，深海中浮起庞大的阴影——深海魔鲸王的神考幻影现身！击败它，海神之光将重塑小舞的身躯。","color":"dark_aqua","italic":false}
function douluo:gameplay/seagod/bind_round
