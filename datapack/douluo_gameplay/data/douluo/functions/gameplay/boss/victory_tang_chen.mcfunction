execute at @e[type=minecraft:marker,tag=dl_boss_anchor_tang_chen,limit=1] as @a[distance=..80] run function douluo:gameplay/boss/reward_tang_chen
execute as @e[type=minecraft:marker,tag=dl_boss_anchor_tang_chen,limit=1] at @s if dimension douluo:boss_arena run function douluo:gameplay/boss/arena_leave_tang_chen
kill @e[type=minecraft:marker,tag=dl_boss_anchor_tang_chen]
kill @e[type=minecraft:item_display,tag=dl_boss_model_tang_chen]
kill @e[type=!minecraft:player,tag=dl_boss_tang_chen]
kill @e[type=!minecraft:player,tag=dl_add_tang_chen]
