execute if score @s dl_god_trial matches 2 if score @s dl_god_trial_p matches 0 at @s if entity @e[type=minecraft:marker,tag=dl_gt_asura_s1,distance=..2.6] run function douluo:gameplay/god/step_asura_1
execute if score @s dl_god_trial matches 2 if score @s dl_god_trial_p matches 1 at @s if entity @e[type=minecraft:marker,tag=dl_gt_asura_s2,distance=..2.6] run function douluo:gameplay/god/step_asura_2
execute if score @s dl_god_trial matches 2 if score @s dl_god_trial_p matches 2 at @s if entity @e[type=minecraft:marker,tag=dl_gt_asura_s3,distance=..2.6] run function douluo:gameplay/god/step_asura_3
execute if score @s dl_god_trial matches 2 if score @s dl_god_trial_p matches 3 unless entity @s[tag=dl_gt_asura_boss_spawned] run function douluo:gameplay/god/spawn_asura_boss
execute if score @s dl_god_trial matches 2 if score @s dl_god_trial_p matches 3 if entity @s[tag=dl_gt_asura_boss_spawned,tag=dl_gt_defeated] run function douluo:gameplay/god/pass_asura
execute if score @s dl_god_trial matches 2 if score @s dl_god_trial_p matches 3 if entity @s[tag=dl_gt_asura_boss_spawned] unless entity @e[tag=dl_gt_asura_boss,distance=..256] run tag @s remove dl_gt_asura_boss_spawned
execute if score @s dl_god_trial matches 2 if score @s dl_god_trial_p matches 0..2 run title @s actionbar {"text":"修罗剑冢 · 参悟剑碑 ","color":"dark_red","extra":[{"score":{"name":"@s","objective":"dl_god_trial_p"},"color":"gold"},{"text":" / 3","color":"white"}]}
execute if score @s dl_god_trial matches 3 if score @s dl_god_trial_p matches 0 at @s if entity @e[type=minecraft:marker,tag=dl_gt_angel_s1,distance=..2.6] run function douluo:gameplay/god/step_angel_1
execute if score @s dl_god_trial matches 3 if score @s dl_god_trial_p matches 1 at @s if entity @e[type=minecraft:marker,tag=dl_gt_angel_s2,distance=..2.6] run function douluo:gameplay/god/step_angel_2
execute if score @s dl_god_trial matches 3 if score @s dl_god_trial_p matches 2 at @s if entity @e[type=minecraft:marker,tag=dl_gt_angel_s3,distance=..2.6] run function douluo:gameplay/god/step_angel_3
execute if score @s dl_god_trial matches 3 if score @s dl_god_trial_p matches 3 at @s if entity @e[type=minecraft:marker,tag=dl_gt_angel_s4,distance=..2.6] run function douluo:gameplay/god/step_angel_4
execute if score @s dl_god_trial matches 3 if score @s dl_god_trial_p matches 4 unless entity @s[tag=dl_gt_angel_boss_spawned] run function douluo:gameplay/god/spawn_angel_boss
execute if score @s dl_god_trial matches 3 if score @s dl_god_trial_p matches 4 if entity @s[tag=dl_gt_angel_boss_spawned,tag=dl_gt_defeated] run function douluo:gameplay/god/pass_angel
execute if score @s dl_god_trial matches 3 if score @s dl_god_trial_p matches 4 if entity @s[tag=dl_gt_angel_boss_spawned] unless entity @e[tag=dl_gt_angel_boss,distance=..256] run tag @s remove dl_gt_angel_boss_spawned
execute if score @s dl_god_trial matches 3 if score @s dl_god_trial_p matches 0..3 run title @s actionbar {"text":"天使圣殿 · 点亮圣火 ","color":"gold","extra":[{"score":{"name":"@s","objective":"dl_god_trial_p"},"color":"yellow"},{"text":" / 4","color":"white"}]}
execute if score @s dl_god_trial matches 4 if score @s dl_god_trial_p matches 0 at @s if entity @e[type=minecraft:marker,tag=dl_gt_rakshasa_s1,distance=..2.6] run function douluo:gameplay/god/step_rakshasa_1
execute if score @s dl_god_trial matches 4 if score @s dl_god_trial_p matches 1 at @s if entity @e[type=minecraft:marker,tag=dl_gt_rakshasa_s2,distance=..2.6] run function douluo:gameplay/god/step_rakshasa_2
execute if score @s dl_god_trial matches 4 if score @s dl_god_trial_p matches 2 at @s if entity @e[type=minecraft:marker,tag=dl_gt_rakshasa_s3,distance=..2.6] run function douluo:gameplay/god/step_rakshasa_3
execute if score @s dl_god_trial matches 4 if score @s dl_god_trial_p matches 3 unless entity @s[tag=dl_gt_rakshasa_boss_spawned] run function douluo:gameplay/god/spawn_rakshasa_boss
execute if score @s dl_god_trial matches 4 if score @s dl_god_trial_p matches 3 if entity @s[tag=dl_gt_rakshasa_boss_spawned,tag=dl_gt_defeated] run function douluo:gameplay/god/pass_rakshasa
execute if score @s dl_god_trial matches 4 if score @s dl_god_trial_p matches 3 if entity @s[tag=dl_gt_rakshasa_boss_spawned] unless entity @e[tag=dl_gt_rakshasa_boss,distance=..256] run tag @s remove dl_gt_rakshasa_boss_spawned
execute if score @s dl_god_trial matches 4 if score @s dl_god_trial_p matches 0..2 run title @s actionbar {"text":"罗刹魔殿 · 解开魔纹 ","color":"dark_purple","extra":[{"score":{"name":"@s","objective":"dl_god_trial_p"},"color":"yellow"},{"text":" / 3","color":"white"}]}
execute if score @s dl_god_trial matches 5 unless entity @s[tag=dl_gt_food_done_1] at @s if entity @e[type=minecraft:marker,tag=dl_gt_food_s1,distance=..2.6] run function douluo:gameplay/god/food_take_1
execute if score @s dl_god_trial matches 5 unless entity @s[tag=dl_gt_food_done_2] at @s if entity @e[type=minecraft:marker,tag=dl_gt_food_s2,distance=..2.6] run function douluo:gameplay/god/food_take_2
execute if score @s dl_god_trial matches 5 unless entity @s[tag=dl_gt_food_done_3] at @s if entity @e[type=minecraft:marker,tag=dl_gt_food_s3,distance=..2.6] run function douluo:gameplay/god/food_take_3
execute if score @s dl_god_trial matches 5 unless entity @s[tag=dl_gt_food_done_4] at @s if entity @e[type=minecraft:marker,tag=dl_gt_food_s4,distance=..2.6] run function douluo:gameplay/god/food_take_4
execute if score @s dl_god_trial matches 5 unless entity @s[tag=dl_gt_food_done_5] at @s if entity @e[type=minecraft:marker,tag=dl_gt_food_s5,distance=..2.6] run function douluo:gameplay/god/food_take_5
execute if score @s dl_god_trial matches 5 run title @s actionbar {"text":"食神宴阁 · 已呈五味 ","color":"gold","extra":[{"score":{"name":"@s","objective":"dl_god_trial_p"},"color":"yellow"},{"text":" / 5","color":"white"}]}
execute if score @s dl_god_trial matches 6 if score @s dl_god_trial_p matches 0 at @s if entity @e[type=minecraft:marker,tag=dl_gt_jiucai_s1,distance=..2.2] run function douluo:gameplay/god/step_jiucai_1
execute if score @s dl_god_trial matches 6 if score @s dl_god_trial_p matches 1 at @s if entity @e[type=minecraft:marker,tag=dl_gt_jiucai_s2,distance=..2.2] run function douluo:gameplay/god/step_jiucai_2
execute if score @s dl_god_trial matches 6 if score @s dl_god_trial_p matches 2 at @s if entity @e[type=minecraft:marker,tag=dl_gt_jiucai_s3,distance=..2.2] run function douluo:gameplay/god/step_jiucai_3
execute if score @s dl_god_trial matches 6 if score @s dl_god_trial_p matches 3 at @s if entity @e[type=minecraft:marker,tag=dl_gt_jiucai_s4,distance=..2.2] run function douluo:gameplay/god/step_jiucai_4
execute if score @s dl_god_trial matches 6 if score @s dl_god_trial_p matches 4 at @s if entity @e[type=minecraft:marker,tag=dl_gt_jiucai_s5,distance=..2.2] run function douluo:gameplay/god/step_jiucai_5
execute if score @s dl_god_trial matches 6 if score @s dl_god_trial_p matches 5 at @s if entity @e[type=minecraft:marker,tag=dl_gt_jiucai_s6,distance=..2.2] run function douluo:gameplay/god/step_jiucai_6
execute if score @s dl_god_trial matches 6 if score @s dl_god_trial_p matches 6 at @s if entity @e[type=minecraft:marker,tag=dl_gt_jiucai_s7,distance=..2.2] run function douluo:gameplay/god/step_jiucai_7
execute if score @s dl_god_trial matches 6 if score @s dl_god_trial_p matches 7 at @s if entity @e[type=minecraft:marker,tag=dl_gt_jiucai_s8,distance=..2.2] run function douluo:gameplay/god/step_jiucai_8
execute if score @s dl_god_trial matches 6 if score @s dl_god_trial_p matches 8 at @s if entity @e[type=minecraft:marker,tag=dl_gt_jiucai_s9,distance=..2.2] run function douluo:gameplay/god/step_jiucai_9
execute if score @s dl_god_trial matches 6 if score @s dl_god_trial_p matches 0..8 run title @s actionbar {"text":"九彩莲台 · 按序踏瓣 ","color":"light_purple","extra":[{"score":{"name":"@s","objective":"dl_god_trial_p"},"color":"gold"},{"text":" / 9","color":"white"}]}

tag @s remove dl_gt_defeated
