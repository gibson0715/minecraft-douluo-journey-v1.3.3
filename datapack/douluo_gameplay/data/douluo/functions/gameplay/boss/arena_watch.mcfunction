execute as @a[tag=dl_in_arena] unless score #arena dl_arena_busy matches 1 run tag @s remove dl_in_arena
execute as @a[tag=dl_in_arena] unless score @s dl_arena_round = #arena dl_arena_round run tag @s remove dl_in_arena
execute if score #arena dl_arena_busy matches 1 unless entity @a[tag=dl_in_arena] run function douluo:gameplay/boss/arena_reset
execute if score #arena dl_arena_busy matches 1 if score #arena dl_arena_stage matches 3 in douluo:boss_arena unless entity @e[distance=0..,type=!minecraft:player,tag=dl_boss] unless entity @e[distance=0..,type=minecraft:marker,tag=dl_boss_anchor] run function douluo:gameplay/boss/arena_reset
execute as @a at @s if dimension douluo:boss_arena unless entity @s[tag=dl_in_arena] run function douluo:gameplay/boss/arena_leave_stray
execute if score #arena dl_arena_busy matches 1 if score #arena dl_arena_stage matches 3 unless score #won dl_arena_round = #arena dl_arena_round in douluo:boss_arena unless entity @e[type=!minecraft:player,tag=dl_boss,distance=..60000] run function douluo:gameplay/boss/arena_abort
