scoreboard players set #tick dl_tick 0
# v1304 perf：慢速维护计数，计数器为 1 的秒（每 5 秒一次）才执行整维度清理与 NPC ensure
scoreboard players add #v1304_slow dl_tick 1
execute if score #v1304_slow dl_tick matches 6.. run scoreboard players set #v1304_slow dl_tick 1
# v132_perf：二级节流计数（每 2 秒一次，用于地点检测等非实时逻辑）
scoreboard players add #v132_p2 dl_tick 1
execute if score #v132_p2 dl_tick matches 3.. run scoreboard players set #v132_p2 dl_tick 1
# V1.4.2：首次有玩家在线时，立即清掉其周围已加载区块里的旧剧情 Boss 模型，再进入常规 5 秒维护
execute if score #dl_story_cleanup dl_tick matches 0 if entity @a as @a at @s run function douluo:gameplay/story/cleanup_story_models_near
execute if score #dl_story_cleanup dl_tick matches 0 if entity @a run scoreboard players set #dl_story_cleanup dl_tick 1
function douluo:gameplay/ring/passive_tick
function douluo:gameplay/skills/cloud_3a
# v1.3.4 修订：自然杂物定时清理已迁到模组端 LagGuardManager（每 5 秒按玩家周围 64 格一次实体类查询），
# 不再执行 cleanup_junk 的 13 次全主世界 nbt={} 物品选择器 + data get（魂兽森林/大量掉落物时这是固定卡顿源）。
# v1.3.4 热修：只在区块已加载时补齐势力 NPC；旧存档重复 NPC 的去重已由 LagGuardManager 每 5 秒在玩家 64 格内统一处理。
execute if score #v1304_slow dl_tick matches 1 run function douluo:gameplay/setup/world_npcs
# 海神领域仅每 5 秒检查一次是否已生成，减少每秒扫描 90 个 marker 的开销
execute if data storage douluo:seagod {loading:1b} run function douluo:gameplay/seagod/finish_rebuild
execute if score #v1304_slow dl_tick matches 1 run function douluo:gameplay/seagod/ensure_realm
execute if data storage douluo:god_realm {loading:1b} run function douluo:gameplay/god/finish_rebuild
execute if score #v1304_slow dl_tick matches 1 run function douluo:gameplay/god/ensure_realm
execute as @a run function douluo:gameplay/storyline/ftb_sync
execute if score #v132_p2 dl_tick matches 1 as @a run function douluo:gameplay/train/plot_gate
execute as @a unless entity @s[tag=dl_stone_migrated] run function douluo:gameplay/awaken/migrate_legacy
execute as @a run function douluo:gameplay/god/tick
execute if score #v132_p2 dl_tick matches 1 as @a at @s run function douluo:gameplay/visit/check
execute as @a[scores={dl_visited=10..}] at @s unless entity @s[tag=dl_ex10] run function douluo:gameplay/visit/m10
execute as @a[scores={dl_visited=20..}] at @s unless entity @s[tag=dl_ex20] run function douluo:gameplay/visit/m20
execute as @a[scores={dl_visited=42..}] at @s unless entity @s[tag=dl_ex42] run function douluo:gameplay/visit/m42
execute as @a[scores={dl_shalu_kills=100..}] at @s unless entity @s[tag=dl_hundred] run function douluo:gameplay/shalu/hundred
# v132 百胜之路：里程碑 / 地狱场主截杀布防 / 对手血怒 / 地狱路试炼 / 唐晨演出
function douluo:gameplay/shalu/milestones
execute in douluo:slaughter_city as @e[type=!minecraft:player,tag=dl_shalu_opp] at @s run function douluo:gameplay/shalu/opp_tick
function douluo:gameplay/shalu/hellroad/tick
function douluo:gameplay/shalu/hellroad/entry
function douluo:gameplay/shalu/tangchen_intro_check
execute as @a[scores={dl_mob_kills=10..}] at @s unless entity @s[tag=dl_k10] run function douluo:gameplay/milestones/k10
execute as @a[scores={dl_mob_kills=50..}] at @s unless entity @s[tag=dl_k50] run function douluo:gameplay/milestones/k50
execute as @a[scores={dl_mob_kills=200..}] at @s unless entity @s[tag=dl_k200] run function douluo:gameplay/milestones/k200
function douluo:gameplay/wuhun/tick
execute as @a[scores={dl_bounty=1..}] at @s run function douluo:gameplay/bounty/check
execute in minecraft:overworld as @e[type=!minecraft:player,tag=dl_boss] at @s run function douluo:gameplay/boss/ability_tick
execute in douluo:slaughter_city as @e[type=!minecraft:player,tag=dl_boss] at @s run function douluo:gameplay/boss/ability_tick
execute in douluo:boss_arena as @e[type=!minecraft:player,tag=dl_boss] at @s run function douluo:gameplay/boss/ability_tick
execute in minecraft:overworld run function douluo:gameplay/boss/check_victory
execute in douluo:slaughter_city run function douluo:gameplay/boss/check_victory
execute unless score #dl_final_pose dl_tick matches 1.. in douluo:boss_arena run function douluo:gameplay/boss/check_victory
execute if score #v1304_slow dl_tick matches 1 if score #arena dl_arena_busy matches 0 in douluo:boss_arena as @e[type=!minecraft:player,tag=dl_boss] at @s if dimension douluo:boss_arena run kill @s
execute if score #v1304_slow dl_tick matches 1 if score #arena dl_arena_busy matches 0 in douluo:boss_arena as @e[type=minecraft:item_display,tag=dl_boss_model] at @s if dimension douluo:boss_arena run kill @s
execute if score #v1304_slow dl_tick matches 1 if score #arena dl_arena_busy matches 0 in douluo:boss_arena as @e[type=minecraft:marker,tag=dl_boss_anchor] at @s if dimension douluo:boss_arena run kill @s
execute if score #v1304_slow dl_tick matches 1 if score #arena dl_arena_busy matches 0 in douluo:boss_arena as @e[tag=dl_boss_fx] at @s if dimension douluo:boss_arena run kill @s
# v23：清掉 Boss（岩浆怪载体）死亡分裂出的无 dl_boss 标签小岩浆怪，旧存档每 20 tick 兜底清理一次
execute if score #v1304_slow dl_tick matches 1 in douluo:boss_arena as @e[type=minecraft:magma_cube,tag=!dl_boss] at @s if dimension douluo:boss_arena run kill @s
execute if score #v1304_slow dl_tick matches 1 in minecraft:overworld positioned 1984 75 430 run kill @e[type=minecraft:magma_cube,tag=!dl_boss,distance=..120]
execute if score #v1304_slow dl_tick matches 1 in douluo:slaughter_city as @e[type=minecraft:magma_cube,tag=!dl_boss] at @s if dimension douluo:slaughter_city run kill @s
# v19：4016 已废号（比比东 Boss 模型改用 4188）。任何维度再出现 CustomModelData=4016 的展示实体一律清除，绝不显示紫金教皇。
# v38 性能：NBT 选择器会遍历全部 item_display 并序列化 NBT，是每秒固定开销；改为进服后前 2 秒各清一次，之后不再扫描（旧号已不可能再生成）。
scoreboard players add #v38_old_cleanup dl_tick 1
execute if score #v38_old_cleanup dl_tick matches 1..2 in minecraft:overworld run kill @e[type=minecraft:item_display,nbt={item:{tag:{CustomModelData:4016}}}]
execute if score #v38_old_cleanup dl_tick matches 1..2 in douluo:boss_arena run kill @e[type=minecraft:item_display,nbt={item:{tag:{CustomModelData:4016}}}]
execute if score #v38_old_cleanup dl_tick matches 1..2 in douluo:slaughter_city run kill @e[type=minecraft:item_display,nbt={item:{tag:{CustomModelData:4016}}}]
execute if score #v38_old_cleanup dl_tick matches 1..2 in minecraft:the_nether run kill @e[type=minecraft:item_display,nbt={item:{tag:{CustomModelData:4016}}}]
execute if score #v38_old_cleanup dl_tick matches 1..2 in minecraft:the_end run kill @e[type=minecraft:item_display,nbt={item:{tag:{CustomModelData:4016}}}]
difficulty normal
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned 3584 101 893 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_bi_dong
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned -487 68 664 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_tang_san
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned -490 68 665 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_xiao_wu
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned -483 68 661 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_dai_mubai
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned -485 68 658 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_zhu_zhuqing
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned -494 68 664 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_ning_rongrong
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned -496 68 661 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_oscar
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned -492 68 657 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_ma_hongjun
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned -487 68 657 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_yu_xiaogang
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned 2934 82 -1896 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_tang_hao
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned -3850 118 232 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_bo_sai_xi
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned 3578 72 1041 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_hu_lie_na
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned 3590 72 1041 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_xie_yue
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned 3584 72 1035 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_yan
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned 1332 76 -1788 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_qian_renxue
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned -526 70 -1685 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_du_gu_bo
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned 601 84 -1698 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_chen_xin
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned 595 84 -1698 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_gu_rong
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension douluo:slaughter_city positioned 44 18 -1244 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_tang_chen
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned 1984 75 422 if entity @s[distance=..48] unless entity @e[type=!minecraft:player,tag=dl_boss_titan_ape,distance=..160] run function douluo:gameplay/story/ensure_titan_ape
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned 1984 74 442 if entity @s[distance=..48] unless entity @e[type=!minecraft:player,tag=dl_boss_azure_bull_python,distance=..160] run function douluo:gameplay/story/ensure_azure_bull_python
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned 2196 92 -3196 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_ice_scorpion
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned -2664 66 -354 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_deep_sea_whale
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension douluo:slaughter_city positioned 0 40 334 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_shalu_guide
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension douluo:slaughter_city positioned 0 40 36 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_shalu_emcee
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension douluo:slaughter_city positioned -250 40 257 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_shalu_broker
function douluo:gameplay/boss/arena_watch
function douluo:gameplay/shalu/arena_watch
execute as @a[tag=dl_shalu_entered] at @s unless dimension douluo:slaughter_city run tag @s remove dl_shalu_entered
execute as @a[tag=!dl_shalu_entered] at @s if dimension douluo:slaughter_city run function douluo:gameplay/shalu/on_enter
# v132_perf：非法魂环校验不涉及战斗时序，并入 5 秒慢速维护
execute if score #v1304_slow dl_tick matches 1 as @a[scores={dl_rings=1..}] run function douluo:gameplay/player/fix_illegal_rings
# v35_story_begin
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned 1137.5 88.0 -3006.5 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_story_tavern_bloody
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned -1825 66 542 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_story_shenghun_chief
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned -1819 66 540 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_story_shenghun_courier
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned -1819 66 540 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_story_clues_ch1
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned -2085 68 253 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_story_nuoding_watchman
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned -487 70 377 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_story_suotuo_storyteller
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned -491 68 671 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_story_shrek_gatekeeper
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned 714 67 -56 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_story_xingdou_herbalist
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned 1966 71 424 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_story_lake_warden
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned 1966 71 424 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_story_clues_lake
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned 1353 72 -1680 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_story_tiandou_captain
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned 598 84 -1693 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_story_qibao_apothecary
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned 598 84 -1693 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_story_clues_pharm
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned 3572 72 1046 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_story_wuhun_archivist
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned 3572 72 1046 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_story_clues_arch
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned 3589 101 896 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_story_pope_servant
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned -3844 118 227 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_story_haishen_lampkeeper
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned 2204 92 -3198 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_story_ice_scout
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension douluo:slaughter_city positioned -244 40 257 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_story_shalu_spy
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension douluo:slaughter_city positioned -244 40 257 if entity @s[distance=..48] run function douluo:gameplay/story/ensure_story_shards
function douluo:gameplay/storyline/second_tick
# v35_story_end
# v36_seagod_tick_begin
function douluo:gameplay/seagod/second_tick
execute as @a[tag=dl_killing_domain] at @s run function douluo:gameplay/shalu/killing_domain_aura
# v36_seagod_tick_end
# v130_tangmen_tick_begin
function douluo:gameplay/tangmen/second_tick
execute if score #v1304_slow dl_tick matches 1 as @a at @s if dimension minecraft:overworld positioned 1345 72 -1673 if entity @s[distance=..48] run function douluo:gameplay/tangmen/ensure_lou_gao
# v130_tangmen_tick_end
# v1302_shop_tick_begin
function douluo:gameplay/shop/second_tick
# v1302_shop_tick_end
function douluo:gameplay/boss/relic_restore
