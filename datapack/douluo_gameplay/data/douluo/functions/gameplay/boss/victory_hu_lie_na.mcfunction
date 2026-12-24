execute at @e[type=minecraft:marker,tag=dl_boss_anchor_hu_lie_na,limit=1] as @a[distance=..80] run function douluo:gameplay/boss/reward_hu_lie_na
execute as @e[type=minecraft:marker,tag=dl_boss_anchor_hu_lie_na,limit=1] at @s if dimension douluo:boss_arena run function douluo:gameplay/boss/arena_leave_hu_lie_na
kill @e[type=minecraft:marker,tag=dl_boss_anchor_hu_lie_na]
kill @e[type=minecraft:item_display,tag=dl_boss_model_hu_lie_na]
kill @e[type=!minecraft:player,tag=dl_boss_hu_lie_na]
kill @e[type=!minecraft:player,tag=dl_add_hu_lie_na]
