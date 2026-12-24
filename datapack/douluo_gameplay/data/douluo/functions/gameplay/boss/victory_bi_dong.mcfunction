execute at @e[type=minecraft:marker,tag=dl_boss_anchor_bi_dong,limit=1] as @a[distance=..80] run function douluo:gameplay/boss/reward_bi_dong
execute as @e[type=minecraft:marker,tag=dl_boss_anchor_bi_dong,limit=1] at @s if dimension douluo:boss_arena run function douluo:gameplay/boss/arena_leave_bi_dong
kill @e[type=minecraft:marker,tag=dl_boss_anchor_bi_dong]
kill @e[type=minecraft:item_display,tag=dl_boss_model_bi_dong]
kill @e[type=!minecraft:player,tag=dl_boss_bi_dong]
kill @e[type=!minecraft:player,tag=dl_add_bi_dong]
