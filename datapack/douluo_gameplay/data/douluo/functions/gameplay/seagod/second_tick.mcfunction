function douluo:gameplay/seagod/ensure_realm
scoreboard players add @a dl_seagod 0
scoreboard players add @a dl_seagod_affinity 0
scoreboard players add @a dl_seagod_p 0
scoreboard players add @a dl_seagod_t 0
scoreboard players add @a dl_god 0
execute as @a[tag=dl_god] at @s run function douluo:gameplay/seagod/blessing
execute as @a[scores={dl_seagod=1..9}] at @s if dimension douluo:seagod_realm run function douluo:gameplay/seagod/player_tick
