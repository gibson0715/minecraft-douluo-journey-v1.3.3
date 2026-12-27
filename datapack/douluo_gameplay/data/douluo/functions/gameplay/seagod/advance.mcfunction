scoreboard players operation @s dl_seagod_stage = @s dl_seagod
execute if score @s dl_seagod_stage matches 4..8 unless entity @s[y=-24,dy=11] run function douluo:gameplay/seagod/out_of_bounds
execute if score @s dl_seagod_stage matches 7 if entity @s[tag=dl_sg_active] unless entity @s[x=-113,y=-23,z=98,dx=34,dy=11,dz=34] run function douluo:gameplay/seagod/out_of_bounds
execute if score @s dl_seagod_stage matches 1 unless entity @s[tag=dl_sg_t1] run function douluo:gameplay/seagod/reset_attempt
execute if score @s dl_seagod_stage matches 1 if entity @s[tag=dl_sg_active] positioned 0.5 -20 -149.5 unless entity @s[distance=..29] run function douluo:gameplay/seagod/out_of_bounds
execute if score @s dl_seagod_stage matches 1 if entity @s[tag=dl_sg_active] run function douluo:gameplay/seagod/tick_1
execute if score @s dl_seagod_stage matches 2 unless entity @s[tag=dl_sg_t2] run function douluo:gameplay/seagod/reset_attempt
execute if score @s dl_seagod_stage matches 2 if entity @s[tag=dl_sg_active] positioned 96.5 -20 -114.5 unless entity @s[distance=..28] run function douluo:gameplay/seagod/out_of_bounds
execute if score @s dl_seagod_stage matches 2 if entity @s[tag=dl_sg_active] run function douluo:gameplay/seagod/tick_2
execute if score @s dl_seagod_stage matches 3 unless entity @s[tag=dl_sg_t3] run function douluo:gameplay/seagod/reset_attempt
execute if score @s dl_seagod_stage matches 3 if entity @s[tag=dl_sg_active] positioned 143.5 -20 -45.5 unless entity @s[distance=..19] run function douluo:gameplay/seagod/out_of_bounds
execute if score @s dl_seagod_stage matches 3 if entity @s[tag=dl_sg_active] run function douluo:gameplay/seagod/tick_3
execute if score @s dl_seagod_stage matches 4 unless entity @s[tag=dl_sg_t4] run function douluo:gameplay/seagod/reset_attempt
execute if score @s dl_seagod_stage matches 4 if entity @s[tag=dl_sg_active] positioned 143.5 -20 46.5 unless entity @s[distance=..26] run function douluo:gameplay/seagod/out_of_bounds
execute if score @s dl_seagod_stage matches 4 if entity @s[tag=dl_sg_active] run function douluo:gameplay/seagod/tick_4
execute if score @s dl_seagod_stage matches 5 unless entity @s[tag=dl_sg_t5] run function douluo:gameplay/seagod/reset_attempt
execute if score @s dl_seagod_stage matches 5 if entity @s[tag=dl_sg_active] positioned 96.5 -20 115.5 unless entity @s[distance=..24] run function douluo:gameplay/seagod/out_of_bounds
execute if score @s dl_seagod_stage matches 5 if entity @s[tag=dl_sg_active] run function douluo:gameplay/seagod/tick_5
execute if score @s dl_seagod_stage matches 6 unless entity @s[tag=dl_sg_t6] run function douluo:gameplay/seagod/reset_attempt
execute if score @s dl_seagod_stage matches 6 if entity @s[tag=dl_sg_active] positioned 0.5 -20 150.5 unless entity @s[distance=..20] run function douluo:gameplay/seagod/out_of_bounds
execute if score @s dl_seagod_stage matches 6 if entity @s[tag=dl_sg_active] run function douluo:gameplay/seagod/tick_6
execute if score @s dl_seagod_stage matches 7 unless entity @s[tag=dl_sg_t7] run function douluo:gameplay/seagod/reset_attempt
execute if score @s dl_seagod_stage matches 7 if entity @s[tag=dl_sg_active] positioned -95.5 -20 115.5 unless entity @s[distance=..23] run function douluo:gameplay/seagod/out_of_bounds
execute if score @s dl_seagod_stage matches 7 if entity @s[tag=dl_sg_active] run function douluo:gameplay/seagod/tick_7
execute if score @s dl_seagod_stage matches 8 unless entity @s[tag=dl_sg_t8] run function douluo:gameplay/seagod/reset_attempt
execute if score @s dl_seagod_stage matches 8 if entity @s[tag=dl_sg_active] positioned -142.5 -20 46.5 unless entity @s[distance=..26] run function douluo:gameplay/seagod/out_of_bounds
execute if score @s dl_seagod_stage matches 8 if entity @s[tag=dl_sg_active] run function douluo:gameplay/seagod/tick_8
execute if score @s dl_seagod_stage matches 9 unless entity @s[tag=dl_sg_t9] run function douluo:gameplay/seagod/reset_attempt
execute if score @s dl_seagod_stage matches 9 if entity @s[tag=dl_sg_active] positioned -142.5 -20 -45.5 unless entity @s[distance=..24] run function douluo:gameplay/seagod/out_of_bounds
execute if score @s dl_seagod_stage matches 9 if entity @s[tag=dl_sg_active] run function douluo:gameplay/seagod/tick_9
