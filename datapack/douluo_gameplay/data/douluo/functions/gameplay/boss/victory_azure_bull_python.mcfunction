execute at @e[type=minecraft:marker,tag=dl_boss_anchor_azure_bull_python,limit=1] as @a[distance=..80] run function douluo:gameplay/boss/reward_azure_bull_python
execute as @e[type=minecraft:marker,tag=dl_boss_anchor_azure_bull_python,limit=1] at @s if dimension douluo:boss_arena run function douluo:gameplay/boss/arena_leave_azure_bull_python
kill @e[type=minecraft:marker,tag=dl_boss_anchor_azure_bull_python]
kill @e[type=minecraft:item_display,tag=dl_boss_model_azure_bull_python]
kill @e[type=!minecraft:player,tag=dl_boss_azure_bull_python]
kill @e[type=!minecraft:player,tag=dl_add_azure_bull_python]
