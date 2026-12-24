execute in douluo:boss_arena as @e[type=!minecraft:player,tag=dl_boss] at @s if dimension douluo:boss_arena run kill @s
execute in douluo:boss_arena as @e[type=minecraft:item_display,tag=dl_boss_model] at @s if dimension douluo:boss_arena run kill @s
execute in douluo:boss_arena as @e[type=minecraft:marker,tag=dl_boss_anchor] at @s if dimension douluo:boss_arena run kill @s
execute in douluo:boss_arena positioned 0.5 26 14.5 run function douluo:gameplay/boss/arena_spawn_dispatch
scoreboard players set #arena dl_arena_stage 2
scoreboard players set #arena dl_arena_timer 70
