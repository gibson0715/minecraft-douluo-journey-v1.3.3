execute at @e[type=minecraft:marker,tag=dl_boss_anchor_titan_ape,limit=1] as @a[distance=..80] run function douluo:gameplay/boss/reward_titan_ape
execute as @e[type=minecraft:marker,tag=dl_boss_anchor_titan_ape,limit=1] at @s if dimension douluo:boss_arena run function douluo:gameplay/boss/arena_leave_titan_ape
kill @e[type=minecraft:marker,tag=dl_boss_anchor_titan_ape]
kill @e[type=minecraft:item_display,tag=dl_boss_model_titan_ape]
kill @e[type=!minecraft:player,tag=dl_boss_titan_ape]
kill @e[type=!minecraft:player,tag=dl_add_titan_ape]
