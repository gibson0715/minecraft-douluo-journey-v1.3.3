# Outside the instance retain local grants. In the arena mark only this round and pay after the return trip.
tag @a remove dl_arena_prize
execute at @e[type=minecraft:marker,tag=dl_boss_anchor_deep_sea_whale,limit=1] unless dimension douluo:boss_arena as @a[distance=..80,gamemode=!spectator] run function douluo:gameplay/boss/reward_deep_sea_whale
execute at @e[type=minecraft:marker,tag=dl_boss_anchor_deep_sea_whale,limit=1] if dimension douluo:boss_arena as @a[tag=dl_in_arena,gamemode=!spectator,distance=..80] if score @s dl_arena_round = #arena dl_arena_round run tag @s add dl_arena_prize
execute as @e[type=minecraft:marker,tag=dl_boss_anchor_deep_sea_whale,limit=1] at @s if dimension douluo:boss_arena run function douluo:gameplay/boss/arena_leave_deep_sea_whale
execute as @a[tag=dl_arena_prize] at @s run function douluo:gameplay/boss/reward_deep_sea_whale
tag @a remove dl_arena_prize
kill @e[type=minecraft:marker,tag=dl_boss_anchor_deep_sea_whale]
kill @e[type=minecraft:item_display,tag=dl_boss_model_deep_sea_whale]
kill @e[type=!minecraft:player,tag=dl_boss_deep_sea_whale]
kill @e[type=!minecraft:player,tag=dl_add_deep_sea_whale]
