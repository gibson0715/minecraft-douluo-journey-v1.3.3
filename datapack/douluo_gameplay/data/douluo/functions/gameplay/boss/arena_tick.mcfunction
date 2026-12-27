execute if score #dl_final_pose dl_tick matches 1.. run scoreboard players remove #dl_final_pose dl_tick 1
execute if score #arena dl_arena_busy matches 1 unless entity @a[tag=dl_in_arena] run function douluo:gameplay/boss/arena_reset
execute if score #arena dl_arena_stage matches 1 run scoreboard players remove #arena dl_arena_timer 1
execute if score #arena dl_arena_stage matches 1 if score #arena dl_arena_timer matches ..0 run function douluo:gameplay/boss/arena_spawn_attempt
execute if score #arena dl_arena_stage matches 2 if score #won dl_arena_round = #arena dl_arena_round run scoreboard players set #arena dl_arena_stage 3
execute if score #arena dl_arena_stage matches 2 run scoreboard players remove #arena dl_arena_timer 1
execute if score #arena dl_arena_stage matches 2 if score #arena dl_arena_timer matches 30 in douluo:boss_arena unless entity @e[distance=0..,type=!minecraft:player,tag=dl_boss] run function douluo:gameplay/boss/arena_retry
execute if score #arena dl_arena_stage matches 2 if score #arena dl_arena_timer matches ..0 run function douluo:gameplay/boss/arena_grace_done
execute if score #arena dl_arena_stage matches 3 run function douluo:gameplay/boss/arena_arm_dispatch
execute if score #arena dl_arena_stage matches 3 in douluo:boss_arena unless entity @e[distance=0..,type=minecraft:marker,tag=dl_boss_anchor] run function douluo:gameplay/boss/arena_reset
