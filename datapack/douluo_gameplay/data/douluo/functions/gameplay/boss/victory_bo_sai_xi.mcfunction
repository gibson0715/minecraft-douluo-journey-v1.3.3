execute at @e[type=minecraft:marker,tag=dl_boss_anchor_bo_sai_xi,limit=1] as @a[distance=..80] run function douluo:gameplay/boss/reward_bo_sai_xi
execute as @e[type=minecraft:marker,tag=dl_boss_anchor_bo_sai_xi,limit=1] at @s if dimension douluo:boss_arena run function douluo:gameplay/boss/arena_leave_bo_sai_xi
kill @e[type=minecraft:marker,tag=dl_boss_anchor_bo_sai_xi]
kill @e[type=minecraft:item_display,tag=dl_boss_model_bo_sai_xi]
kill @e[type=!minecraft:player,tag=dl_boss_bo_sai_xi]
kill @e[type=!minecraft:player,tag=dl_add_bo_sai_xi]
