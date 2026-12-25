# v1.3.4 方案二·三重瓶颈：主线瓶颈 + 关键 Boss + 下一魂环
# 旧存档补票：当前魂力已超过某档上限（旧版本没有瓶颈）时自动视为通过该档，保证不降级。
scoreboard players add @s dl_plot_step 0
scoreboard players add @s dl_plot_cap 0

# 1) 序章 + 第一魂环
execute unless entity @s[tag=dl_plot_pass_1] if score @s dl_power matches 11.. run tag @s add dl_plot_pass_1
execute unless entity @s[tag=dl_plot_pass_1] if score @s dl_awakened matches 1 if score @s dl_rings matches 1.. if entity @s[advancements={douluo:gameplay/meditate_first=true,douluo:gameplay/possess=true,douluo:gameplay/skill_first=true,douluo:gameplay/ring_1=true,douluo:gameplay/level_10=true}] run tag @s add dl_plot_pass_1

# 2) 史莱克入学 + 夜溟卷一二幕 + 胡列娜/邪月（二选一）+ 第二魂环
execute unless entity @s[tag=dl_plot_pass_2] if score @s dl_power matches 21.. run tag @s add dl_plot_pass_2
execute unless entity @s[tag=dl_plot_pass_2] if score @s dl_b23 matches 1 if score @s dl_story matches 7.. if score @s dl_rings matches 2.. if entity @s[advancements={douluo:gameplay/boss/hu_lie_na=true}] run tag @s add dl_plot_pass_2
execute unless entity @s[tag=dl_plot_pass_2] if score @s dl_b23 matches 1 if score @s dl_story matches 7.. if score @s dl_rings matches 2.. if entity @s[advancements={douluo:gameplay/boss/xie_yue=true}] run tag @s add dl_plot_pass_2

# 3) 索托/天斗地区 + 第三幕《天斗暗潮》 + 唐三 + 第三魂环
execute unless entity @s[tag=dl_plot_pass_3] if score @s dl_power matches 31.. run tag @s add dl_plot_pass_3
execute unless entity @s[tag=dl_plot_pass_3] if score @s dl_b24 matches 1 if score @s dl_b28 matches 1 if score @s dl_story matches 10.. if score @s dl_rings matches 3.. if entity @s[advancements={douluo:gameplay/boss/tang_san=true}] run tag @s add dl_plot_pass_3

# 4) 天斗/星罗地区节点 + 唐门工坊支线开启并击败墨问 + 第四魂环
execute unless entity @s[tag=dl_plot_pass_4] if score @s dl_power matches 41.. run tag @s add dl_plot_pass_4
execute unless entity @s[tag=dl_plot_pass_4] if score @s dl_b28 matches 1 if score @s dl_b39 matches 1 if score @s dl_tm_story matches 3.. if score @s dl_rings matches 4.. if entity @s[advancements={douluo:gameplay/tangmen/trial_win=true}] run tag @s add dl_plot_pass_4

# 5) 七宝琉璃宗/天斗/星罗节点 + 古榕 + 第五魂环
execute unless entity @s[tag=dl_plot_pass_5] if score @s dl_power matches 51.. run tag @s add dl_plot_pass_5
execute unless entity @s[tag=dl_plot_pass_5] if score @s dl_b19 matches 1 if score @s dl_b28 matches 1 if score @s dl_b39 matches 1 if score @s dl_rings matches 5.. if entity @s[advancements={douluo:gameplay/boss/gu_rong=true}] run tag @s add dl_plot_pass_5

# 6) 昊天宗/昊山村 + 第四幕/抉择之路（dl_story>=12） + 唐昊 + 第六魂环
execute unless entity @s[tag=dl_plot_pass_6] if score @s dl_power matches 61.. run tag @s add dl_plot_pass_6
execute unless entity @s[tag=dl_plot_pass_6] if score @s dl_b9 matches 1 if score @s dl_b8 matches 1 if score @s dl_story matches 12.. if score @s dl_rings matches 6.. if entity @s[advancements={douluo:gameplay/boss/tang_hao=true}] run tag @s add dl_plot_pass_6

# 7) 极北/海神岛 + 海神九考前 3 考 + 波塞西 + 第七魂环
execute unless entity @s[tag=dl_plot_pass_7] if score @s dl_power matches 71.. run tag @s add dl_plot_pass_7
execute unless entity @s[tag=dl_plot_pass_7] if score @s dl_b13 matches 1 if score @s dl_b6 matches 1 if score @s dl_seagod matches 4.. if score @s dl_rings matches 7.. if entity @s[advancements={douluo:gameplay/boss/bo_sai_xi=true}] run tag @s add dl_plot_pass_7

# 8) 武魂城/杀戮之都 + 地狱路三段试炼完成 + 比比东 + 第八魂环
execute unless entity @s[tag=dl_plot_pass_8] if score @s dl_power matches 81.. run tag @s add dl_plot_pass_8
execute unless entity @s[tag=dl_plot_pass_8] if score @s dl_b31 matches 1 if score @s dl_b21 matches 1 if score @s dl_rings matches 8.. if entity @s[advancements={douluo:gameplay/boss/bi_dong=true,douluo:gameplay/shalu/hellroad_clear=true}] run tag @s add dl_plot_pass_8

# 9) 任一神位传承 + 终章完结（dl_story 15） + 深海魔鲸王 + 第九魂环
execute unless entity @s[tag=dl_plot_pass_9] if score @s dl_power matches 91.. run tag @s add dl_plot_pass_9
execute unless entity @s[tag=dl_plot_pass_9] if score @s dl_god_done matches 1.. if score @s dl_story matches 15.. if score @s dl_rings matches 9.. if entity @s[advancements={douluo:gameplay/boss/deep_sea_whale=true}] run tag @s add dl_plot_pass_9

# 2) 换算当前瓶颈档位（1..9 = 当前卡点；10 = 全部通过）
scoreboard players set @s dl_plot_step 1
execute if entity @s[tag=dl_plot_pass_1] run scoreboard players set @s dl_plot_step 2
execute if entity @s[tag=dl_plot_pass_2] run scoreboard players set @s dl_plot_step 3
execute if entity @s[tag=dl_plot_pass_3] run scoreboard players set @s dl_plot_step 4
execute if entity @s[tag=dl_plot_pass_4] run scoreboard players set @s dl_plot_step 5
execute if entity @s[tag=dl_plot_pass_5] run scoreboard players set @s dl_plot_step 6
execute if entity @s[tag=dl_plot_pass_6] run scoreboard players set @s dl_plot_step 7
execute if entity @s[tag=dl_plot_pass_7] run scoreboard players set @s dl_plot_step 8
execute if entity @s[tag=dl_plot_pass_8] run scoreboard players set @s dl_plot_step 9
execute if entity @s[tag=dl_plot_pass_9] run scoreboard players set @s dl_plot_step 10
scoreboard players operation @s dl_plot_cap = @s dl_plot_step
scoreboard players operation @s dl_plot_cap *= #10 dl_const
execute if score @s dl_plot_cap matches 100.. run scoreboard players set @s dl_plot_cap 99
# v1.3.4 v49：取得神位 + 九环圆满 → 主线瓶颈不再限制百级，解锁 Lv.100
execute if score @s dl_god_done matches 1.. if score @s dl_rings matches 9.. run scoreboard players set @s dl_plot_cap 100
