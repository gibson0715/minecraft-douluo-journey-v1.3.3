function douluo:gameplay/seagod/reset_attempt
execute if score @s dl_seagod matches 1 positioned 0.5 -20 -149.5 unless entity @s[distance=..29] run tag @s add dl_sg_move
execute if score @s dl_seagod matches 2 positioned 96.5 -20 -114.5 unless entity @s[distance=..28] run tag @s add dl_sg_move
execute if score @s dl_seagod matches 3 positioned 143.5 -20 -45.5 unless entity @s[distance=..19] run tag @s add dl_sg_move
execute if score @s dl_seagod matches 4 positioned 143.5 -20 46.5 unless entity @s[distance=..26] run tag @s add dl_sg_move
execute if score @s dl_seagod matches 5 positioned 96.5 -20 115.5 unless entity @s[distance=..24] run tag @s add dl_sg_move
execute if score @s dl_seagod matches 6 positioned 0.5 -20 150.5 unless entity @s[distance=..20] run tag @s add dl_sg_move
execute if score @s dl_seagod matches 7 positioned -95.5 -20 115.5 unless entity @s[distance=..23] run tag @s add dl_sg_move
execute if score @s dl_seagod matches 8 positioned -142.5 -20 46.5 unless entity @s[distance=..26] run tag @s add dl_sg_move
execute if score @s dl_seagod matches 9 positioned -142.5 -20 -45.5 unless entity @s[distance=..24] run tag @s add dl_sg_move
execute if entity @s[tag=dl_sg_move] run function douluo:gameplay/seagod/enter
execute if entity @s[tag=dl_sg_move] run return 0
execute if score @s dl_seagod matches 1 positioned 0.5 -20 -149.5 if entity @e[type=minecraft:marker,tag=dl_sg_t1_cp1,distance=..32] run function douluo:gameplay/seagod/stage_1_start
execute if score @s dl_seagod matches 2 positioned 96.5 -20 -114.5 if entity @e[type=minecraft:marker,tag=dl_sg_t2_m1,distance=..32] run function douluo:gameplay/seagod/stage_2_start
execute if score @s dl_seagod matches 3 positioned 143.5 -20 -45.5 if entity @e[type=minecraft:marker,tag=dl_sg_t3_pillar,distance=..32] run function douluo:gameplay/seagod/stage_3_start
execute if score @s dl_seagod matches 4 positioned 143.5 -20 46.5 if entity @a[tag=dl_sg_active,tag=dl_sg_t4,gamemode=!spectator,scores={dl_seagod=4,dl_sg_quit=0,dl_sg_dead=0},distance=..26,limit=1] run title @s actionbar {"text":"本岛已有考生。可协助战斗，待其离场后轮到你。","color":"yellow"}
execute if score @s dl_seagod matches 4 positioned 143.5 -20 46.5 if entity @a[tag=dl_sg_active,tag=dl_sg_t4,gamemode=!spectator,scores={dl_seagod=4,dl_sg_quit=0,dl_sg_dead=0},distance=..26,limit=1] run return 0
execute if score @s dl_seagod matches 4 positioned 143.5 -20 46.5 if entity @e[type=minecraft:marker,tag=dl_sg_t4_arena,distance=..32] run function douluo:gameplay/seagod/stage_4_start
execute if score @s dl_seagod matches 5 positioned 96.5 -20 115.5 if entity @a[tag=dl_sg_active,tag=dl_sg_t5,gamemode=!spectator,scores={dl_seagod=5,dl_sg_quit=0,dl_sg_dead=0},distance=..24,limit=1] run title @s actionbar {"text":"本岛已有考生。可协助战斗，待其离场后轮到你。","color":"yellow"}
execute if score @s dl_seagod matches 5 positioned 96.5 -20 115.5 if entity @a[tag=dl_sg_active,tag=dl_sg_t5,gamemode=!spectator,scores={dl_seagod=5,dl_sg_quit=0,dl_sg_dead=0},distance=..24,limit=1] run return 0
execute if score @s dl_seagod matches 5 positioned 96.5 -20 115.5 if entity @e[type=minecraft:marker,tag=dl_sg_t5_p1,distance=..32] run function douluo:gameplay/seagod/stage_5_start
execute if score @s dl_seagod matches 6 positioned 0.5 -20 150.5 if entity @a[tag=dl_sg_active,tag=dl_sg_t6,gamemode=!spectator,scores={dl_seagod=6,dl_sg_quit=0,dl_sg_dead=0},distance=..20,limit=1] run title @s actionbar {"text":"本岛已有考生。可协助战斗，待其离场后轮到你。","color":"yellow"}
execute if score @s dl_seagod matches 6 positioned 0.5 -20 150.5 if entity @a[tag=dl_sg_active,tag=dl_sg_t6,gamemode=!spectator,scores={dl_seagod=6,dl_sg_quit=0,dl_sg_dead=0},distance=..20,limit=1] run return 0
execute if score @s dl_seagod matches 6 positioned 0.5 -20 150.5 if entity @e[type=minecraft:marker,tag=dl_sg_t6_pillar1,distance=..32] run function douluo:gameplay/seagod/stage_6_start
execute if score @s dl_seagod matches 7 positioned -95.5 -20 115.5 if entity @a[tag=dl_sg_active,tag=dl_sg_t7,gamemode=!spectator,scores={dl_seagod=7,dl_sg_quit=0,dl_sg_dead=0},distance=..23,limit=1] run title @s actionbar {"text":"本岛已有考生。可协助战斗，待其离场后轮到你。","color":"yellow"}
execute if score @s dl_seagod matches 7 positioned -95.5 -20 115.5 if entity @a[tag=dl_sg_active,tag=dl_sg_t7,gamemode=!spectator,scores={dl_seagod=7,dl_sg_quit=0,dl_sg_dead=0},distance=..23,limit=1] run return 0
execute if score @s dl_seagod matches 7 positioned -95.5 -20 115.5 if entity @a[tag=dl_sg_pulled,distance=..25] run return 0
execute if score @s dl_seagod matches 7 positioned -95.5 -20 115.5 if entity @e[type=minecraft:marker,tag=dl_sg_altar_marker,distance=..32] run function douluo:gameplay/seagod/stage_7_start
execute if score @s dl_seagod matches 8 positioned -142.5 -20 46.5 if entity @a[tag=dl_sg_active,tag=dl_sg_t8,gamemode=!spectator,scores={dl_seagod=8,dl_sg_quit=0,dl_sg_dead=0},distance=..26,limit=1] run title @s actionbar {"text":"本岛已有考生。可协助战斗，待其离场后轮到你。","color":"yellow"}
execute if score @s dl_seagod matches 8 positioned -142.5 -20 46.5 if entity @a[tag=dl_sg_active,tag=dl_sg_t8,gamemode=!spectator,scores={dl_seagod=8,dl_sg_quit=0,dl_sg_dead=0},distance=..26,limit=1] run return 0
execute if score @s dl_seagod matches 8 positioned -142.5 -20 46.5 if entity @e[type=minecraft:marker,tag=dl_sg_t8_lamp1,distance=..32] run function douluo:gameplay/seagod/stage_8_start
execute if score @s dl_seagod matches 9 positioned -142.5 -20 -45.5 if entity @e[type=minecraft:marker,tag=dl_sg_t9_g1,distance=..32] run function douluo:gameplay/seagod/stage_9_start
