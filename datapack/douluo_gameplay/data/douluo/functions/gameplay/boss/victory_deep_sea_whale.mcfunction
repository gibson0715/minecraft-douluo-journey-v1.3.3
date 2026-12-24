execute at @e[type=minecraft:marker,tag=dl_boss_anchor_deep_sea_whale,limit=1] as @a[distance=..80] run function douluo:gameplay/boss/reward_deep_sea_whale
execute as @e[type=minecraft:marker,tag=dl_boss_anchor_deep_sea_whale,limit=1] at @s if dimension douluo:boss_arena run function douluo:gameplay/boss/arena_leave_deep_sea_whale
kill @e[type=minecraft:marker,tag=dl_boss_anchor_deep_sea_whale]
kill @e[type=minecraft:item_display,tag=dl_boss_model_deep_sea_whale]
kill @e[type=!minecraft:player,tag=dl_boss_deep_sea_whale]
kill @e[type=!minecraft:player,tag=dl_add_deep_sea_whale]
