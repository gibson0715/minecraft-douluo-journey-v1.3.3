# 首领模组按动态血量比例处理血怒，旧版对手仍走原逻辑。
execute if entity @s[tag=dl_scene_trial_01] run return 0
execute if entity @s[tag=dl_scene_trial_02] run return 0
execute if entity @s[tag=dl_scene_trial_03] run return 0
execute if entity @s[tag=dl_scene_trial_04] run return 0
execute if entity @s[tag=dl_scene_trial_05] run return 0
execute if entity @s[tag=dl_scene_trial_06] run return 0
# v132 血怒：对手生命低于 35% 时进入血怒（力量 I + 速度 I，一次性）
execute store result score #shalu_hp dl_tmp2 run data get entity @s Health
execute if entity @s[tag=dl_shalu_opp_t1] if score #shalu_hp dl_tmp2 matches ..140 unless entity @s[tag=dl_shalu_enraged] run function douluo:gameplay/shalu/enrage
execute if entity @s[tag=dl_shalu_opp_t2] if score #shalu_hp dl_tmp2 matches ..612 unless entity @s[tag=dl_shalu_enraged] run function douluo:gameplay/shalu/enrage
execute if entity @s[tag=dl_shalu_opp_t3] if score #shalu_hp dl_tmp2 matches ..1575 unless entity @s[tag=dl_shalu_enraged] run function douluo:gameplay/shalu/enrage
execute if entity @s[tag=dl_shalu_opp_a1] if score #shalu_hp dl_tmp2 matches ..2800 unless entity @s[tag=dl_shalu_enraged] run function douluo:gameplay/shalu/enrage
execute if entity @s[tag=dl_shalu_opp_a2] if score #shalu_hp dl_tmp2 matches ..7000 unless entity @s[tag=dl_shalu_enraged] run function douluo:gameplay/shalu/enrage
execute if entity @s[tag=dl_shalu_opp_a3] if score #shalu_hp dl_tmp2 matches ..15750 unless entity @s[tag=dl_shalu_enraged] run function douluo:gameplay/shalu/enrage
