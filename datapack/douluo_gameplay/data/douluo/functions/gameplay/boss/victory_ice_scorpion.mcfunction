execute at @e[type=minecraft:marker,tag=dl_boss_anchor_ice_scorpion,limit=1] as @a[distance=..80] run function douluo:gameplay/boss/reward_ice_scorpion
execute as @e[type=minecraft:marker,tag=dl_boss_anchor_ice_scorpion,limit=1] at @s if dimension douluo:boss_arena run function douluo:gameplay/boss/arena_leave_ice_scorpion
kill @e[type=minecraft:marker,tag=dl_boss_anchor_ice_scorpion]
kill @e[type=minecraft:item_display,tag=dl_boss_model_ice_scorpion]
kill @e[type=!minecraft:player,tag=dl_boss_ice_scorpion]
kill @e[type=!minecraft:player,tag=dl_add_ice_scorpion]
