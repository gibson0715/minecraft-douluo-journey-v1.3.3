execute at @e[type=minecraft:marker,tag=dl_boss_anchor_tang_hao,limit=1] as @a[distance=..80] run function douluo:gameplay/boss/reward_tang_hao
execute as @e[type=minecraft:marker,tag=dl_boss_anchor_tang_hao,limit=1] at @s if dimension douluo:boss_arena run function douluo:gameplay/boss/arena_leave_tang_hao
kill @e[type=minecraft:marker,tag=dl_boss_anchor_tang_hao]
kill @e[type=minecraft:item_display,tag=dl_boss_model_tang_hao]
kill @e[type=!minecraft:player,tag=dl_boss_tang_hao]
kill @e[type=!minecraft:player,tag=dl_add_tang_hao]
