# v50 性能：唐门秘境内的每秒维护（Boss 清理与技能计时）。仅在唐门秘境内有玩家时由 tangmen/second_tick 门控调用，无人时不执行。
execute in douluo:tangmen_realm positioned 0 -16 18 unless entity @a[scores={dl_tm_fight=1},distance=..256] run kill @e[type=!minecraft:player,tag=dl_boss_tangmen_trial]
execute in douluo:tangmen_realm positioned 0 -16 18 unless entity @a[scores={dl_tm_fight=1},distance=..256] run kill @e[tag=dl_boss_model_tangmen_trial]
execute in douluo:tangmen_realm positioned 0 -16 18 unless entity @a[scores={dl_tm_fight=1},distance=..256] run kill @e[tag=dl_boss_anchor_tangmen_trial]
execute in douluo:tangmen_realm positioned 0 -16 18 unless entity @a[scores={dl_tm_fight=2},distance=..256] run kill @e[type=!minecraft:player,tag=dl_boss_garden_guardian]
execute in douluo:tangmen_realm positioned 0 -16 18 unless entity @a[scores={dl_tm_fight=2},distance=..256] run kill @e[tag=dl_boss_model_garden_guardian]
execute in douluo:tangmen_realm positioned 0 -16 18 unless entity @a[scores={dl_tm_fight=2},distance=..256] run kill @e[tag=dl_boss_anchor_garden_guardian]
execute in douluo:tangmen_realm as @e[tag=dl_boss_tangmen_trial] run scoreboard players add @s dl_tm_cd 1
execute in douluo:tangmen_realm as @e[tag=dl_boss_tangmen_trial,scores={dl_tm_cd=3..3}] at @s run function douluo:gameplay/tangmen/trial_volley
execute in douluo:tangmen_realm as @e[tag=dl_boss_tangmen_trial,scores={dl_tm_cd=5..5}] at @s run function douluo:gameplay/tangmen/trial_blast
execute in douluo:tangmen_realm as @e[tag=dl_boss_tangmen_trial,scores={dl_tm_cd=5..5}] run scoreboard players set @s dl_tm_cd 0
execute in douluo:tangmen_realm as @e[tag=dl_boss_garden_guardian] run scoreboard players add @s dl_tm_cd 1
execute in douluo:tangmen_realm as @e[tag=dl_boss_garden_guardian,scores={dl_tm_cd=2..2}] at @s run function douluo:gameplay/tangmen/garden_mist
execute in douluo:tangmen_realm as @e[tag=dl_boss_garden_guardian,scores={dl_tm_cd=4..4}] at @s run function douluo:gameplay/tangmen/garden_burst
execute in douluo:tangmen_realm as @e[tag=dl_boss_garden_guardian,scores={dl_tm_cd=4..4}] run scoreboard players set @s dl_tm_cd 0
