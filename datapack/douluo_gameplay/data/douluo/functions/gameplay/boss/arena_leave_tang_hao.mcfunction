scoreboard players set #arena dl_arena_busy 0
scoreboard players set #arena dl_arena_stage 0
scoreboard players set #arena dl_arena_timer 0
scoreboard players set #arena dl_arena_boss 0
execute in minecraft:overworld as @a[tag=dl_in_arena] run tp @s 2934 82 -1896 0 0
title @a[tag=dl_in_arena] title {"text":"挑 战 胜 利","italic":false,"color":"gold","bold":true}
title @a[tag=dl_in_arena] subtitle {"text":"已返回「唐昊」所在处","italic":false,"color":"gray"}
title @a[tag=dl_in_arena] times 8 45 15
tellraw @a[tag=dl_in_arena] {"text":"已从 Boss 战场返回「昊山村 / 昊天宗」。","italic":false,"color":"aqua"}
execute as @a[tag=dl_in_arena,tag=dl_relic_25] at @s unless dimension douluo:boss_arena run function douluo:gameplay/boss/relic_tang_hao
tag @a remove dl_in_arena
tag @a remove dl_arena_lead
