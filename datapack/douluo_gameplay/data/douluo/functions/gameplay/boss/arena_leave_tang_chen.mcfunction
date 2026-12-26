scoreboard players set #arena dl_arena_busy 0
scoreboard players set #arena dl_arena_stage 0
scoreboard players set #arena dl_arena_timer 0
scoreboard players set #arena dl_arena_boss 0
execute in douluo:slaughter_city as @a[tag=dl_in_arena] run tp @s 44 18 -1244 0 0
title @a[tag=dl_in_arena] title {"text":"挑 战 胜 利","italic":false,"color":"gold","bold":true}
title @a[tag=dl_in_arena] subtitle {"text":"已返回「唐晨」所在处","italic":false,"color":"gray"}
title @a[tag=dl_in_arena] times 8 45 15
tellraw @a[tag=dl_in_arena] {"text":"已从 Boss 战场返回「杀戮之都·杀神祭坛（需百胜）」。","italic":false,"color":"aqua"}
execute as @a[tag=dl_in_arena,tag=dl_relic_27] at @s unless dimension douluo:boss_arena run function douluo:gameplay/boss/relic_tang_chen
tag @a remove dl_in_arena
tag @a remove dl_arena_lead
