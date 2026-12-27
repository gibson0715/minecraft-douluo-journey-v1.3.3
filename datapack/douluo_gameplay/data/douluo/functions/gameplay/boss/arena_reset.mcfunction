scoreboard players reset #dl_final_pose dl_tick
execute in douluo:boss_arena as @e[type=!minecraft:player,tag=dl_boss] at @s if dimension douluo:boss_arena run kill @s
# v23：清掉旧存档里 Boss 死亡分裂出来、不带 dl_boss 标签的小岩浆怪残留（防止出现“小号泰坦巨猿/天青牛蟒”）
execute in douluo:boss_arena as @e[type=minecraft:magma_cube,tag=!dl_boss] at @s if dimension douluo:boss_arena run kill @s
execute in douluo:boss_arena as @e[type=minecraft:item_display,tag=dl_boss_model] at @s if dimension douluo:boss_arena run kill @s
execute in douluo:boss_arena as @e[type=minecraft:marker,tag=dl_boss_anchor] at @s if dimension douluo:boss_arena run kill @s
execute in douluo:boss_arena as @e[type=minecraft:item] at @s if dimension douluo:boss_arena run kill @s
tag @a remove dl_in_arena
tag @a remove dl_arena_lead
scoreboard players set #arena dl_arena_busy 0
scoreboard players set #arena dl_arena_stage 0
scoreboard players set #arena dl_arena_timer 0
scoreboard players set #arena dl_arena_retry 0
scoreboard players set #arena dl_arena_boss 0
