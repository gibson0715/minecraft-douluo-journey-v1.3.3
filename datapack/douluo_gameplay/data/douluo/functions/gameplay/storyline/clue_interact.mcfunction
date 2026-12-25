# 右键线索 / 魂核碎片入口（由模组 dl_story_clue 标签调用）
# v47：任务已过 / 当前阶段不在此处调查时，也给一段「已调查」趣味对话，避免右键毫无反应
tag @s remove dl_clue_ran
execute if score @s dl_story matches 1 unless entity @s[tag=dl_ch1_done] run tag @s add dl_clue_ran
execute if score @s dl_story matches 4 unless entity @s[tag=dl_story_lake_clues_done] run tag @s add dl_clue_ran
execute if score @s dl_story matches 8 unless entity @s[tag=dl_story_pharmacy_done] run tag @s add dl_clue_ran
execute if score @s dl_story matches 9 unless entity @s[tag=dl_story_archive_done] run tag @s add dl_clue_ran
execute if score @s dl_story matches 12 run tag @s add dl_clue_ran
execute if entity @s[tag=dl_clue_ran] if score @s dl_story matches 1 run function douluo:gameplay/storyline/clue_ch1
execute if entity @s[tag=dl_clue_ran] if score @s dl_story matches 4 run function douluo:gameplay/storyline/clue_lake
execute if entity @s[tag=dl_clue_ran] if score @s dl_story matches 8 run function douluo:gameplay/storyline/clue_pharm
execute if entity @s[tag=dl_clue_ran] if score @s dl_story matches 9 run function douluo:gameplay/storyline/clue_arch
execute if entity @s[tag=dl_clue_ran] if score @s dl_story matches 12 run function douluo:gameplay/storyline/clue_shard
execute unless entity @s[tag=dl_clue_ran] run function douluo:gameplay/storyline/clue_done_chat
tag @s remove dl_clue_ran