scoreboard objectives add dl_power dummy
scoreboard objectives add dl_realm dummy
scoreboard objectives add dl_rings dummy
scoreboard objectives add dl_wuhun dummy
scoreboard objectives add dl_direction dummy
scoreboard objectives add dl_awakened dummy
scoreboard objectives add dl_joined dummy
scoreboard objectives add dl_pid dummy
scoreboard objectives add dl_tick dummy
scoreboard objectives add dl_tmp dummy
scoreboard objectives add dl_boss_hp dummy
scoreboard objectives add dl_tmp_q dummy
scoreboard objectives add dl_tmp2 dummy
# V1.3.3 第三批：杂物清理用临时计分板（存放掉落物 Age，按分数区间清理）
scoreboard objectives add dl_item_age dummy
scoreboard objectives add dl_item_keep dummy
scoreboard objectives add dl_cl_id dummy
scoreboard objectives add dl_cl_owner dummy
scoreboard objectives add dl_cd_meditate dummy
scoreboard objectives add dl_cd_possess dummy
scoreboard objectives add dl_cd_true dummy
scoreboard objectives add dl_form_wid dummy
scoreboard objectives add dl_bc0 dummy
scoreboard objectives add dl_bc1 dummy
scoreboard objectives add dl_bc2 dummy
scoreboard objectives add dl_bc3 dummy
scoreboard objectives add dl_bc4 dummy
scoreboard objectives add dl_bc5 dummy
scoreboard objectives add dl_cd_skill1 dummy
scoreboard objectives add dl_cd_skill2 dummy
scoreboard objectives add dl_cd_skill3 dummy
scoreboard objectives add dl_cd_skill4 dummy
scoreboard objectives add dl_cd_skill5 dummy
scoreboard objectives add dl_cd_skill6 dummy
scoreboard objectives add dl_cd_skill7 dummy
scoreboard objectives add dl_cd_skill8 dummy
scoreboard objectives add dl_cd_skill9 dummy
scoreboard objectives add dl_cd_skill10 dummy
scoreboard objectives add dl_possess_time dummy
scoreboard objectives add dl_zhen_time dummy
scoreboard objectives add dl_shalu_kills dummy
scoreboard objectives add dl_visited dummy
scoreboard objectives add dl_pvp_prev dummy
scoreboard objectives add dl_pvp_delta dummy
scoreboard objectives add dl_const dummy
scoreboard objectives add dl_crouch_prev dummy
scoreboard objectives add dl_crouch_delta dummy
scoreboard objectives add dl_sneak_flag dummy
scoreboard objectives add dl_mana dummy
scoreboard objectives add dl_mana_max dummy
scoreboard objectives add dl_mana_regen dummy
scoreboard objectives add dl_mana_extra dummy
scoreboard objectives add dl_xtg dummy
scoreboard objectives add dl_tang_san_defeated dummy
scoreboard objectives add dl_cap dummy
scoreboard objectives add dl_plot_step dummy
scoreboard objectives add dl_plot_cap dummy
scoreboard objectives add dl_exp dummy
scoreboard objectives add dl_exp_need dummy
scoreboard objectives add dl_exp_cfg dummy
scoreboard objectives add dl_ring1 dummy
# v27 魂环年份 / 来源魂兽 / 加成（与 mod STAT_NAMES 对应）
scoreboard objectives add dl_ring_bonus dummy
scoreboard objectives add dl_ringyr1 dummy
scoreboard objectives add dl_ringyr2 dummy
scoreboard objectives add dl_ringyr3 dummy
scoreboard objectives add dl_ringyr4 dummy
scoreboard objectives add dl_ringyr5 dummy
scoreboard objectives add dl_ringyr6 dummy
scoreboard objectives add dl_ringyr7 dummy
scoreboard objectives add dl_ringyr8 dummy
scoreboard objectives add dl_ringyr9 dummy
scoreboard objectives add dl_ringsp1 dummy
scoreboard objectives add dl_ringsp2 dummy
scoreboard objectives add dl_ringsp3 dummy
scoreboard objectives add dl_ringsp4 dummy
scoreboard objectives add dl_ringsp5 dummy
scoreboard objectives add dl_ringsp6 dummy
scoreboard objectives add dl_ringsp7 dummy
scoreboard objectives add dl_ringsp8 dummy
scoreboard objectives add dl_ringsp9 dummy
scoreboard objectives add dl_ring2 dummy
scoreboard objectives add dl_ring3 dummy
scoreboard objectives add dl_ring4 dummy
scoreboard objectives add dl_ring5 dummy
scoreboard objectives add dl_ring6 dummy
scoreboard objectives add dl_ring7 dummy
scoreboard objectives add dl_ring8 dummy
scoreboard objectives add dl_ring9 dummy
scoreboard objectives add dl_b1 dummy
scoreboard objectives add dl_b2 dummy
scoreboard objectives add dl_b3 dummy
scoreboard objectives add dl_b4 dummy
scoreboard objectives add dl_b5 dummy
scoreboard objectives add dl_b6 dummy
scoreboard objectives add dl_b7 dummy
scoreboard objectives add dl_b8 dummy
scoreboard objectives add dl_b9 dummy
scoreboard objectives add dl_b10 dummy
scoreboard objectives add dl_b11 dummy
scoreboard objectives add dl_b12 dummy
scoreboard objectives add dl_b13 dummy
scoreboard objectives add dl_b14 dummy
scoreboard objectives add dl_b15 dummy
scoreboard objectives add dl_b16 dummy
scoreboard objectives add dl_b17 dummy
scoreboard objectives add dl_b18 dummy
scoreboard objectives add dl_b19 dummy
scoreboard objectives add dl_b20 dummy
scoreboard objectives add dl_b21 dummy
scoreboard objectives add dl_b22 dummy
scoreboard objectives add dl_b23 dummy
scoreboard objectives add dl_b24 dummy
scoreboard objectives add dl_b25 dummy
scoreboard objectives add dl_b26 dummy
scoreboard objectives add dl_b27 dummy
scoreboard objectives add dl_b28 dummy
scoreboard objectives add dl_b29 dummy
scoreboard objectives add dl_b30 dummy
scoreboard objectives add dl_b31 dummy
scoreboard objectives add dl_b32 dummy
scoreboard objectives add dl_b33 dummy
scoreboard objectives add dl_b34 dummy
scoreboard objectives add dl_b35 dummy
scoreboard objectives add dl_b36 dummy
scoreboard objectives add dl_b37 dummy
scoreboard objectives add dl_b38 dummy
scoreboard objectives add dl_b39 dummy
scoreboard objectives add dl_b40 dummy
scoreboard objectives add dl_b41 dummy
scoreboard objectives add dl_b42 dummy
scoreboard objectives remove dl_trigger
scoreboard objectives add dl_trigger trigger
# V1.4.1 双模式：1 = 战斗态（按 G 开启武魂），0 = 探索态；客户端 HUD / 交互开关依据
scoreboard objectives add dl_combat dummy
scoreboard objectives add dl_rc minecraft.used:minecraft.snowball
scoreboard objectives add dl_crouch minecraft.custom:minecraft.sneak_time
scoreboard objectives add dl_pvp_kills playerKillCount
scoreboard objectives add dl_mob_kills totalKillCount
scoreboard objectives add dl_deaths deathCount
scoreboard players set #1 dl_const 1
scoreboard players set #2 dl_const 2
scoreboard players set #3 dl_const 3
scoreboard players set #4 dl_const 4
scoreboard players set #5 dl_const 5
scoreboard players set #6 dl_const 6
scoreboard players set #7 dl_const 7
scoreboard players set #8 dl_const 8
scoreboard players set #9 dl_const 9
scoreboard players set #10 dl_const 10
scoreboard players set #11 dl_const 11
scoreboard players set #12 dl_const 12
scoreboard players set #13 dl_const 13
scoreboard players set #14 dl_const 14
scoreboard players set #15 dl_const 15
scoreboard players set #16 dl_const 16
scoreboard players set #97 dl_const 97
scoreboard players set #100 dl_const 100
scoreboard players add #next_pid dl_tmp 0
scoreboard players add #tick dl_tick 0
gamerule keepInventory true
gamerule announceAdvancements false
gamerule doImmediateRespawn true
tellraw @a {"text":"【斗罗大陆 v17】魂师玩法层已加载：按 C 打开魂师面板，按 G 一键召唤/收回武魂并开启魂环，数字键 1~4 释放魂技，长按 R 呼出左侧魂技栏。","italic":false,"color":"gold","bold":true}
tellraw @a [{"text":"输入 ","italic":false,"color":"gray"},{"text":"/function douluo:gameplay/help","color":"yellow","clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help"},"hoverEvent":{"action":"show_text","contents":"点击查看魂师玩法帮助"}},{"text":" 查看玩法说明。","italic":false,"color":"gray"}]
scoreboard objectives add dl_bounty dummy
scoreboard objectives add dl_bounty_base dummy
scoreboard objectives add dl_bounty_target dummy
scoreboard objectives add dl_bounty_gold dummy
scoreboard objectives add dl_bounty_crystal dummy
scoreboard objectives add dl_bounty_done dummy
scoreboard objectives add dl_bone dummy
team add dl_peace
team modify dl_peace friendlyFire false
team modify dl_peace collisionRule never
function douluo:gameplay/setup/world_npcs
scoreboard objectives add dl_story_near dummy
scoreboard objectives add dl_story_shown dummy
scoreboard objectives add dl_arena_busy dummy
scoreboard objectives add dl_arena_round dummy
scoreboard objectives add dl_arena_stage dummy
scoreboard objectives add dl_arena_timer dummy
scoreboard objectives add dl_arena_boss dummy
scoreboard objectives add dl_arena_retry dummy
execute in douluo:boss_arena run forceload remove -16 -16 32 32
execute in douluo:boss_arena run forceload add -6 -6 6 6
difficulty normal
function douluo:gameplay/story/migrate_v14_giants
execute in minecraft:overworld run forceload add 1968 416 1999 447
function douluo:gameplay/story/dedupe_giants_load
execute in minecraft:overworld run forceload remove 1968 416 1999 447
function douluo:gameplay/story/dedupe_v17_load
# v35_story_begin
scoreboard objectives add dl_story dummy
scoreboard objectives add dl_story_choice1 dummy
scoreboard objectives add dl_story_choice2 dummy
scoreboard objectives add dl_story_path dummy
scoreboard objectives add dl_story_final dummy
scoreboard objectives add dl_story_end dummy
scoreboard objectives add dl_story_clue dummy
scoreboard objectives add dl_story_camp_wave dummy
scoreboard objectives add dl_story_shards dummy
function douluo:gameplay/storyline/load_init
# v35_story_end
# v1.3.1：禁用 v1.7 遗留的启动 dedupe 迁移（每档启动强加载 25 个 NPC 区块再卸载保存，造成进服/切维度卡顿；NPC 早已去重）
scoreboard players set #v17_dedupe dl_tick 1000
# v36_seagod_begin
scoreboard objectives add dl_seagod dummy
scoreboard objectives add dl_seagod_affinity dummy
scoreboard objectives add dl_seagod_p dummy
scoreboard objectives add dl_seagod_t dummy
scoreboard objectives add dl_seagod_stage dummy
scoreboard objectives add dl_god dummy
scoreboard players add @a dl_seagod 0
scoreboard players add @a dl_seagod_affinity 0
scoreboard players add @a dl_seagod_p 0
scoreboard players add @a dl_seagod_t 0
scoreboard players add @a dl_seagod_stage 0
scoreboard players add @a dl_god 0
execute in douluo:seagod_realm run forceload add -4 -4 4 4
function douluo:gameplay/seagod/load
# v36_seagod_end
# v130_tangmen_begin
scoreboard objectives add dl_sb_migrated dummy
scoreboard objectives add dl_forge_lv dummy
scoreboard objectives add dl_forge_exp dummy
scoreboard objectives add dl_alch_lv dummy
scoreboard objectives add dl_alch_exp dummy
scoreboard objectives add dl_herb_mask dummy
scoreboard objectives add dl_tm_passive dummy
scoreboard objectives add dl_tm_story dummy
scoreboard objectives add dl_tm_fight dummy
scoreboard objectives add dl_tm_harvest dummy
scoreboard objectives add dl_tm_built dummy
scoreboard objectives add dl_tm_cd dummy
scoreboard objectives add dl_sb_q0 dummy
scoreboard objectives add dl_sb_q1 dummy
scoreboard objectives add dl_sb_q2 dummy
scoreboard objectives add dl_sb_q3 dummy
scoreboard objectives add dl_sb_q4 dummy
scoreboard objectives add dl_sb_q5 dummy
scoreboard objectives add dl_sb_a0 dummy
scoreboard objectives add dl_sb_a1 dummy
scoreboard objectives add dl_sb_a2 dummy
scoreboard objectives add dl_sb_a3 dummy
scoreboard objectives add dl_sb_a4 dummy
scoreboard objectives add dl_sb_a5 dummy
function douluo:gameplay/tangmen/load
# v130_tangmen_end
scoreboard objectives add dl_gold dummy
scoreboard objectives add dl_tool dummy

# v1303_arena_wall_fix_begin
execute unless score #awall_ver dl_tmp matches 1 run scoreboard players set #awall dl_tmp 0
execute unless score #awall_ver dl_tmp matches 1 run scoreboard players set #awall_wait dl_tmp 0
execute unless score #awall_ver dl_tmp matches 1 run scoreboard players set #awall_done dl_tmp 0
scoreboard players set #awall_ver dl_tmp 1
# v1303_arena_wall_fix_end
scoreboard objectives add dl_ftb_story dummy
scoreboard objectives add dl_god_id dummy
scoreboard objectives add dl_god_done dummy
scoreboard objectives add dl_god_ring dummy
scoreboard objectives add dl_god_skill dummy
scoreboard objectives add dl_ring10 dummy
# v132 百胜之路 / 地狱路 / 战力系统 objectives
scoreboard objectives add dl_shalu_ambush dummy
scoreboard objectives add dl_hr_active dummy
scoreboard objectives add dl_hr_stage dummy
scoreboard objectives add dl_hr_timer dummy
scoreboard objectives add dl_combat_power dummy
# v132：清理地狱路可能残留的临时强加载区块（试炼中离线/崩服兜底）
execute in douluo:slaughter_city run forceload remove 0 -430 0 -430
execute in douluo:slaughter_city run forceload remove 0 -730 0 -730
execute in douluo:slaughter_city run forceload remove 0 -1010 0 -1010
# v1.3.4: 兼容旧存档觉醒使改名并移除觉醒石商品
function douluo:gameplay/setup/fix_awaken_master
scoreboard objectives add dl_god_trial dummy
scoreboard objectives add dl_god_trial_p dummy
scoreboard objectives add dl_god_trial_tmp dummy
# V1.4.0：旧存档若曾持久化 douluoSkillTerrain=false，这里一次性恢复默认开启（野外可破坏，斗罗保护区仍由模组判定保护）
execute unless data storage douluo:config {terrain_default_v140:1b} run gamerule douluoSkillTerrain true
execute unless data storage douluo:config {terrain_default_v140:1b} run data modify storage douluo:config terrain_default_v140 set value 1b
