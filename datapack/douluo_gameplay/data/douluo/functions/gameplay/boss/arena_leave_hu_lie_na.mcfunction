scoreboard players set #arena dl_arena_busy 0
scoreboard players set #arena dl_arena_stage 0
scoreboard players set #arena dl_arena_timer 0
scoreboard players set #arena dl_arena_boss 0
execute in minecraft:overworld as @a[tag=dl_in_arena] run tp @s 3578 72 1041 0 0
title @a[tag=dl_in_arena] title {"text":"挑 战 胜 利","italic":false,"color":"gold","bold":true}
title @a[tag=dl_in_arena] subtitle {"text":"已返回「胡列娜」所在处","italic":false,"color":"gray"}
title @a[tag=dl_in_arena] times 8 45 15
tellraw @a[tag=dl_in_arena] {"text":"已从 Boss 战场返回「武魂城大广场 / 教皇殿前」。","italic":false,"color":"aqua"}
tag @a remove dl_in_arena
tag @a remove dl_arena_lead
