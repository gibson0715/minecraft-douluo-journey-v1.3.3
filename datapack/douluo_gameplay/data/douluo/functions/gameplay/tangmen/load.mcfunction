# v1.3.1 唐门秘境加载初始化
# v1.3.1 修复唐门卡顿：不再整片 forceload（121 区块常驻加载/首次进入卡顿 3~6 秒）。
# NPC 自愈（second_tick）仅在玩家处于唐门且靠近 NPC ≤48 格时执行，此时区块一定已加载；
# 这里清理旧版/测试残留的强制加载区块，避免后台常驻 tick。
execute in douluo:tangmen_realm run forceload remove all
scoreboard players add @a dl_sb_q0 0
scoreboard players add @a dl_sb_a0 0
scoreboard players add @a dl_sb_q1 0
scoreboard players add @a dl_sb_a1 0
scoreboard players add @a dl_sb_q2 0
scoreboard players add @a dl_sb_a2 0
scoreboard players add @a dl_sb_q3 0
scoreboard players add @a dl_sb_a3 0
scoreboard players add @a dl_sb_q4 0
scoreboard players add @a dl_sb_a4 0
scoreboard players add @a dl_sb_q5 0
scoreboard players add @a dl_sb_a5 0
scoreboard players add @a dl_sb_migrated 0
scoreboard players add @a dl_forge_lv 0
scoreboard players add @a dl_forge_exp 0
scoreboard players add @a dl_alch_lv 0
scoreboard players add @a dl_alch_exp 0
scoreboard players add @a dl_herb_mask 0
scoreboard players add @a dl_tm_passive 0
scoreboard players add @a dl_tm_story 0
scoreboard players add @a dl_tm_fight 0
scoreboard players add @a dl_tm_harvest 0
scoreboard players add @a dl_tm_built 0
scoreboard players add @a dl_tm_cd 0
