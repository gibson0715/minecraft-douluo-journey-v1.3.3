# V1.3.3 第三批：ensure_realm 已移到 global/second_tick 的 5 秒慢速维护中执行
scoreboard players add @a dl_seagod 0
scoreboard players add @a dl_seagod_affinity 0
scoreboard players add @a dl_seagod_p 0
scoreboard players add @a dl_seagod_t 0
scoreboard players add @a dl_god 0
# v50 性能：海神祝福改为每 3 秒续期一次（效果持续 7 秒），粒子每 6 秒一次，降低每秒的 effect 指令与粒子包开销
execute if score #v132_p2 dl_tick matches 1 as @a[tag=dl_god] at @s run function douluo:gameplay/seagod/blessing
execute if score #v1304_slow dl_tick matches 1 as @a[tag=dl_god] at @s run particle minecraft:glow ~ ~1 ~ 0.8 1.2 0.8 0.02 4
# V1.3.3 第三批：老存档海神神装外观一次性升级（旧下界合金版 → douluo:seagod_* 自定义神装）
execute as @a[tag=dl_sg_complete,tag=!dl_sg_armor_v2] at @s run function douluo:gameplay/seagod/migrate_armor
execute as @a[tag=dl_sg_pulled] at @s unless dimension douluo:seagod_realm run tag @s remove dl_sg_pulled
scoreboard players remove @a[tag=dl_sg_pulled] dl_sg_glow 1
tag @a[tag=dl_sg_pulled,scores={dl_sg_glow=..0}] remove dl_sg_pulled
execute as @a[tag=dl_sg_active] at @s unless dimension douluo:seagod_realm run function douluo:gameplay/seagod/reset_attempt
execute as @a[tag=dl_sg_active,gamemode=spectator] run function douluo:gameplay/seagod/reset_attempt
execute as @a[tag=dl_sg_active,scores={dl_sg_dead=1..}] run function douluo:gameplay/seagod/reset_attempt
execute as @a[tag=dl_sg_active,scores={dl_sg_quit=1..}] run function douluo:gameplay/seagod/reset_attempt
execute unless data storage douluo:seagod {built:1b,layout:141} run return 0
execute as @a[tag=dl_sg_pending] at @s run function douluo:gameplay/seagod/enter
execute as @a[scores={dl_seagod=1..9},gamemode=!spectator,tag=!dl_sg_pulled] at @s if dimension douluo:seagod_realm unless entity @s[nbt={Health:0.0f}] run function douluo:gameplay/seagod/player_tick
execute in douluo:seagod_realm positioned 0 -20 0 if entity @e[tag=dl_sg_mob,distance=..260] run function douluo:gameplay/seagod/cleanup_orphans
