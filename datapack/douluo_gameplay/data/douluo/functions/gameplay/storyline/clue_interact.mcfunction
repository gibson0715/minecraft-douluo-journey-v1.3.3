# 右键线索 / 魂核碎片入口（由模组 dl_story_clue 标签调用）
execute if score @s dl_story matches 1 unless entity @s[tag=dl_ch1_done] run function douluo:gameplay/storyline/clue_ch1
execute if score @s dl_story matches 4 unless entity @s[tag=dl_story_lake_clues_done] run function douluo:gameplay/storyline/clue_lake
execute if score @s dl_story matches 8 unless entity @s[tag=dl_story_pharmacy_done] run function douluo:gameplay/storyline/clue_pharm
execute if score @s dl_story matches 9 unless entity @s[tag=dl_story_archive_done] run function douluo:gameplay/storyline/clue_arch
execute if score @s dl_story matches 12 run function douluo:gameplay/storyline/clue_shard
