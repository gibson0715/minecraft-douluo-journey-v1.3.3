execute in douluo:boss_arena as @e[type=minecraft:magma_cube,tag=dl_boss] at @s facing entity @p[tag=dl_in_arena] eyes run tp @s ~ ~ ~ ~ 0
execute in douluo:boss_arena as @e[type=minecraft:magma_cube,tag=dl_boss] at @s unless entity @a[tag=dl_in_arena,distance=..13] if entity @a[tag=dl_in_arena,distance=..48] run tp @s ^ ^ ^0.10
execute if score #arena dl_arena_busy matches 1 unless entity @a[tag=dl_in_arena] run function douluo:gameplay/boss/arena_reset
execute if score #arena dl_arena_stage matches 1 run scoreboard players remove #arena dl_arena_timer 1
execute if score #arena dl_arena_stage matches 1 if score #arena dl_arena_timer matches ..0 run function douluo:gameplay/boss/arena_spawn_attempt
execute if score #arena dl_arena_stage matches 2 run scoreboard players remove #arena dl_arena_timer 1
execute if score #arena dl_arena_stage matches 2 if score #arena dl_arena_timer matches 30 in douluo:boss_arena unless entity @e[type=!minecraft:player,tag=dl_boss] run function douluo:gameplay/boss/arena_retry
execute if score #arena dl_arena_stage matches 2 if score #arena dl_arena_timer matches ..0 run function douluo:gameplay/boss/arena_grace_done
execute if score #arena dl_arena_stage matches 3 run function douluo:gameplay/boss/arena_arm_dispatch
execute if score #arena dl_arena_stage matches 3 in douluo:boss_arena unless entity @e[type=minecraft:marker,tag=dl_boss_anchor] run function douluo:gameplay/boss/arena_reset
