# V1.3.3 第三批：ensure_realm 已移到 global/second_tick 的 5 秒慢速维护中执行
scoreboard players add @a dl_seagod 0
scoreboard players add @a dl_seagod_affinity 0
scoreboard players add @a dl_seagod_p 0
scoreboard players add @a dl_seagod_t 0
scoreboard players add @a dl_god 0
execute as @a[tag=dl_god] at @s run function douluo:gameplay/seagod/blessing
# V1.3.3 第三批：老存档海神神装外观一次性升级（旧下界合金版 → douluo:seagod_* 自定义神装）
execute as @a[tag=dl_sg_complete,tag=!dl_sg_armor_v2] at @s run function douluo:gameplay/seagod/migrate_armor
execute as @a[scores={dl_seagod=1..9}] at @s if dimension douluo:seagod_realm run function douluo:gameplay/seagod/player_tick
