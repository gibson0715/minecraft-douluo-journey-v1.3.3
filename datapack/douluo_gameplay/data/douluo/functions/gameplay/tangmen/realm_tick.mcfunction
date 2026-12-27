# v50 性能：唐门秘境内的每秒维护（Boss 清理，技能由 BossBattle 统一处理）。仅在唐门秘境内有玩家时由 tangmen/second_tick 门控调用，无人时不执行。
execute in douluo:tangmen_realm positioned 0 -16 18 unless entity @a[scores={dl_tm_fight=1},distance=..256] run kill @e[distance=..256,type=!minecraft:player,tag=dl_boss_tangmen_trial]
execute in douluo:tangmen_realm positioned 0 -16 18 unless entity @a[scores={dl_tm_fight=1},distance=..256] run kill @e[distance=..256,tag=dl_boss_model_tangmen_trial]
execute in douluo:tangmen_realm positioned 0 -16 18 unless entity @a[scores={dl_tm_fight=1},distance=..256] run kill @e[distance=..256,tag=dl_boss_anchor_tangmen_trial]
execute in douluo:tangmen_realm positioned 0 -16 18 unless entity @a[scores={dl_tm_fight=2},distance=..256] run kill @e[distance=..256,type=!minecraft:player,tag=dl_boss_garden_guardian]
execute in douluo:tangmen_realm positioned 0 -16 18 unless entity @a[scores={dl_tm_fight=2},distance=..256] run kill @e[distance=..256,tag=dl_boss_model_garden_guardian]
execute in douluo:tangmen_realm positioned 0 -16 18 unless entity @a[scores={dl_tm_fight=2},distance=..256] run kill @e[distance=..256,tag=dl_boss_anchor_garden_guardian]
