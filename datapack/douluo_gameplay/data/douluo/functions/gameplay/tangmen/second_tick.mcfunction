# v1.3.0 唐门秘境每秒逻辑：药园采集冷却 / 玩家进入时构建秘境 / NPC 保险自愈 / 战斗清理 / 讨伐结算
execute as @a[scores={dl_tm_harvest=1..}] run scoreboard players remove @s dl_tm_harvest 1
execute as @a at @s if dimension douluo:tangmen_realm run function douluo:gameplay/tangmen/ensure_realm
# v1.3.1 修复卡顿：仅在玩家位于唐门且靠近对应 NPC（≤48 格，确保区块已加载）时，每 5 秒兜底一次 ensure（内含去重 + 缺失补建）。
# 无玩家在唐门时不执行，避免未加载区块里反复 summon 形成实体堆积。
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension douluo:tangmen_realm positioned 0 -16 18 if entity @s[distance=..48] run function douluo:gameplay/tangmen/ensure_tangmen_keeper
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension douluo:tangmen_realm positioned 67 -16 56 if entity @s[distance=..48] run function douluo:gameplay/tangmen/ensure_dugu_garden
execute as @a[scores={dl_tm_fight=1..}] at @s unless dimension douluo:tangmen_realm run scoreboard players set @s dl_tm_fight 0
execute as @a[tag=dl_nofly] unless score @s dl_tm_fight matches 1..2 run tag @s remove dl_nofly
# v50 性能：唐门秘境内有玩家时才执行 realm_tick（@e[type=player] 在 execute in 下仍会选中其他维度的玩家，故改用逐玩家维度判定 + 标志位）
scoreboard players set #v50_tm_in dl_tick 0
execute as @a at @s if dimension douluo:tangmen_realm run scoreboard players set #v50_tm_in dl_tick 1
execute if score #v50_tm_in dl_tick matches 1 in douluo:tangmen_realm run function douluo:gameplay/tangmen/realm_tick
execute as @a[scores={dl_tm_fight=1}] at @s if dimension douluo:tangmen_realm if entity @s[tag=dl_tm_defeated] run function douluo:gameplay/tangmen/reward_trial
execute as @a[scores={dl_tm_fight=2}] at @s if dimension douluo:tangmen_realm if entity @s[tag=dl_tm_defeated] run function douluo:gameplay/tangmen/reward_garden

execute as @a[scores={dl_tm_fight=1}] at @s if dimension douluo:tangmen_realm unless entity @e[tag=dl_boss_tangmen_trial,distance=..160] run scoreboard players set @s dl_tm_fight 0

execute as @a[scores={dl_tm_fight=2}] at @s if dimension douluo:tangmen_realm unless entity @e[tag=dl_boss_garden_guardian,distance=..160] run scoreboard players set @s dl_tm_fight 0
tag @a[tag=dl_tm_defeated] remove dl_tm_defeated
