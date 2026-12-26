function douluo:gameplay/boss/arena_reset
scoreboard players set #arena dl_arena_busy 1
scoreboard players set #arena dl_arena_stage 1
scoreboard players set #arena dl_arena_timer 20
scoreboard players set #arena dl_arena_retry 0
scoreboard players set #arena dl_arena_boss 13
function douluo:gameplay/boss/arena_party
execute in douluo:boss_arena as @a[tag=dl_in_arena] run tp @s 14344.5 26 8192.5 0 0
execute in douluo:boss_arena positioned 14344.5 26 8192.5 run playsound douluo:true_body master @a[tag=dl_in_arena] ~ ~ ~ 1.0 0.9
title @a[tag=dl_in_arena] title {"text":"『比比东』","italic":false,"color":"red","bold":true}
title @a[tag=dl_in_arena] subtitle {"text":"武魂城 · 教皇大殿 · 击败即可返回","italic":false,"color":"gold"}
title @a[tag=dl_in_arena] times 8 50 16
tellraw @a[tag=dl_in_arena] [{"text":"【Boss 战场】已进入独立挑战维度，","italic":false,"color":"gold"},{"text":"在这里无法破坏或放置任何方块","italic":false,"color":"red","bold":true},{"text":"；附近 16 格内的队友一同参战。","italic":false,"color":"gold"}]
tag @a remove dl_arena_ready
