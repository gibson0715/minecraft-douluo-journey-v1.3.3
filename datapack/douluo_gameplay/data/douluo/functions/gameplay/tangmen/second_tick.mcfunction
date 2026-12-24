# v1.3.0 唐门秘境每秒逻辑：药园采集冷却 / 玩家进入时构建秘境 / NPC 保险自愈 / 战斗清理 / Boss 技能 / 讨伐结算
execute as @a[scores={dl_tm_harvest=1..}] run scoreboard players remove @s dl_tm_harvest 1
execute as @a at @s if dimension douluo:tangmen_realm run function douluo:gameplay/tangmen/ensure_realm
# v1.3.1 修复卡顿：仅在玩家位于唐门且靠近对应 NPC（≤48 格，确保区块已加载）时，每 5 秒兜底一次 ensure（内含去重 + 缺失补建）。
# 无玩家在唐门时不执行，避免未加载区块里反复 summon 形成实体堆积。
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension douluo:tangmen_realm positioned 0 -16 18 if entity @s[distance=..48] run function douluo:gameplay/tangmen/ensure_tangmen_keeper
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension douluo:tangmen_realm positioned 67 -16 56 if entity @s[distance=..48] run function douluo:gameplay/tangmen/ensure_dugu_garden
execute as @a[scores={dl_tm_fight=1..}] at @s unless dimension douluo:tangmen_realm run scoreboard players set @s dl_tm_fight 0
execute as @a[tag=dl_nofly] unless score @s dl_tm_fight matches 1..2 run tag @s remove dl_nofly
execute in douluo:tangmen_realm unless entity @a[scores={dl_tm_fight=1}] run kill @e[type=!minecraft:player,tag=dl_boss_tangmen_trial]
execute in douluo:tangmen_realm unless entity @a[scores={dl_tm_fight=1}] run kill @e[tag=dl_boss_model_tangmen_trial]
execute in douluo:tangmen_realm unless entity @a[scores={dl_tm_fight=1}] run kill @e[tag=dl_boss_anchor_tangmen_trial]
execute in douluo:tangmen_realm unless entity @a[scores={dl_tm_fight=2}] run kill @e[type=!minecraft:player,tag=dl_boss_garden_guardian]
execute in douluo:tangmen_realm unless entity @a[scores={dl_tm_fight=2}] run kill @e[tag=dl_boss_model_garden_guardian]
execute in douluo:tangmen_realm unless entity @a[scores={dl_tm_fight=2}] run kill @e[tag=dl_boss_anchor_garden_guardian]
execute in douluo:tangmen_realm as @e[tag=dl_boss_tangmen_trial] run scoreboard players add @s dl_tm_cd 1
execute in douluo:tangmen_realm as @e[tag=dl_boss_tangmen_trial,scores={dl_tm_cd=3..3}] at @s run function douluo:gameplay/tangmen/trial_volley
execute in douluo:tangmen_realm as @e[tag=dl_boss_tangmen_trial,scores={dl_tm_cd=5..5}] at @s run function douluo:gameplay/tangmen/trial_blast
execute in douluo:tangmen_realm as @e[tag=dl_boss_tangmen_trial,scores={dl_tm_cd=5..5}] run scoreboard players set @s dl_tm_cd 0
execute in douluo:tangmen_realm as @e[tag=dl_boss_garden_guardian] run scoreboard players add @s dl_tm_cd 1
execute in douluo:tangmen_realm as @e[tag=dl_boss_garden_guardian,scores={dl_tm_cd=2..2}] at @s run function douluo:gameplay/tangmen/garden_mist
execute in douluo:tangmen_realm as @e[tag=dl_boss_garden_guardian,scores={dl_tm_cd=4..4}] at @s run function douluo:gameplay/tangmen/garden_burst
execute in douluo:tangmen_realm as @e[tag=dl_boss_garden_guardian,scores={dl_tm_cd=4..4}] run scoreboard players set @s dl_tm_cd 0
execute as @a[scores={dl_tm_fight=1}] at @s if dimension douluo:tangmen_realm unless entity @e[type=!minecraft:player,tag=dl_boss_tangmen_trial,distance=..128] run function douluo:gameplay/tangmen/reward_trial
execute as @a[scores={dl_tm_fight=2}] at @s if dimension douluo:tangmen_realm unless entity @e[type=!minecraft:player,tag=dl_boss_garden_guardian,distance=..128] run function douluo:gameplay/tangmen/reward_garden
