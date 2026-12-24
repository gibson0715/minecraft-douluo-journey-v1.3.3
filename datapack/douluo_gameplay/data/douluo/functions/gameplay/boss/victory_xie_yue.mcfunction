execute at @e[type=minecraft:marker,tag=dl_boss_anchor_xie_yue,limit=1] as @a[distance=..80] run function douluo:gameplay/boss/reward_xie_yue
execute as @e[type=minecraft:marker,tag=dl_boss_anchor_xie_yue,limit=1] at @s if dimension douluo:boss_arena run function douluo:gameplay/boss/arena_leave_xie_yue
kill @e[type=minecraft:marker,tag=dl_boss_anchor_xie_yue]
kill @e[type=minecraft:item_display,tag=dl_boss_model_xie_yue]
kill @e[type=!minecraft:player,tag=dl_boss_xie_yue]
kill @e[type=!minecraft:player,tag=dl_add_xie_yue]
