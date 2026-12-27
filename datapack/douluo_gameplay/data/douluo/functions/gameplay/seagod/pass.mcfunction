execute unless data storage douluo:seagod {built:1b,layout:141} run return 0
execute unless dimension douluo:seagod_realm run return 0
execute unless entity @s[tag=dl_sg_active,gamemode=!spectator] run return 0
tag @s remove dl_sg_active
tag @s remove dl_sg_t1
tag @s remove dl_sg_t2
tag @s remove dl_sg_t3
tag @s remove dl_sg_t4
tag @s remove dl_sg_t5
tag @s remove dl_sg_t6
tag @s remove dl_sg_t7
tag @s remove dl_sg_t8
tag @s remove dl_sg_t9
scoreboard players operation @s dl_seagod_stage = @s dl_seagod
scoreboard players set @s dl_seagod_p 0
scoreboard players set @s dl_seagod_t 0
execute if score @s dl_seagod_stage matches 1 run function douluo:gameplay/seagod/pass_1
execute if score @s dl_seagod_stage matches 2 run function douluo:gameplay/seagod/pass_2
execute if score @s dl_seagod_stage matches 3 run function douluo:gameplay/seagod/pass_3
execute if score @s dl_seagod_stage matches 4 run function douluo:gameplay/seagod/pass_4
execute if score @s dl_seagod_stage matches 5 run function douluo:gameplay/seagod/pass_5
execute if score @s dl_seagod_stage matches 6 run function douluo:gameplay/seagod/pass_6
execute if score @s dl_seagod_stage matches 7 run function douluo:gameplay/seagod/pass_7
execute if score @s dl_seagod_stage matches 8 run function douluo:gameplay/seagod/pass_8
execute if score @s dl_seagod_stage matches 9 run function douluo:gameplay/seagod/pass_9
