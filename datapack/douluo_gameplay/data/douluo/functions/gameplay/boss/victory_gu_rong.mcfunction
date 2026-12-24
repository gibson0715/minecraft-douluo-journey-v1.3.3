execute at @e[type=minecraft:marker,tag=dl_boss_anchor_gu_rong,limit=1] as @a[distance=..80] run function douluo:gameplay/boss/reward_gu_rong
execute as @e[type=minecraft:marker,tag=dl_boss_anchor_gu_rong,limit=1] at @s if dimension douluo:boss_arena run function douluo:gameplay/boss/arena_leave_gu_rong
kill @e[type=minecraft:marker,tag=dl_boss_anchor_gu_rong]
kill @e[type=minecraft:item_display,tag=dl_boss_model_gu_rong]
kill @e[type=!minecraft:player,tag=dl_boss_gu_rong]
kill @e[type=!minecraft:player,tag=dl_add_gu_rong]
