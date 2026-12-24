scoreboard players set @s dl_story 0
scoreboard players set @s dl_story_choice1 0
scoreboard players set @s dl_story_choice2 0
scoreboard players set @s dl_story_path 0
scoreboard players set @s dl_story_final 0
scoreboard players set @s dl_story_end 0
scoreboard players set @s dl_story_clue 0
scoreboard players set @s dl_story_camp_wave 0
scoreboard players set @s dl_story_shards 0
tag @s remove dl_story_letter_shown
tag @s remove dl_story_qinghe_heard
tag @s remove dl_story_chenbo_heard
tag @s remove dl_story_clear_tag
tag @s remove dl_story_boss_fight
tag @s remove dl_story_done
tag @s remove dl_story_end_1
tag @s remove dl_story_end_2
tag @s remove dl_story_end_3
tag @s remove dl_story_end_4
tag @s remove dl_gift_story_shrek
tag @s remove dl_gift_story_wuhun
tag @s remove dl_gift_story_haishen
tag @s remove dl_gift_story_ice
tag @s remove dl_ch1_got1
tag @s remove dl_ch1_got2
tag @s remove dl_ch1_got3
tag @s remove dl_ch1_track
tag @s remove dl_ch1_done
tag @s remove dl_lake_got1
tag @s remove dl_lake_got2
tag @s remove dl_lake_got3
tag @s remove dl_story_lake_clues_done
tag @s remove dl_pharm_got1
tag @s remove dl_pharm_got2
tag @s remove dl_pharm_got3
tag @s remove dl_story_pharmacy_hunt
tag @s remove dl_story_pharmacy_done
tag @s remove dl_arch_got1
tag @s remove dl_arch_got2
tag @s remove dl_arch_got3
tag @s remove dl_story_archive_hunt
tag @s remove dl_story_archive_done
tag @s remove dl_shard_got1
tag @s remove dl_shard_got2
tag @s remove dl_shard_got3
tag @s remove dl_story_shards_done
execute in minecraft:overworld run kill @e[type=!minecraft:player,tag=dl_story_foe]
execute in minecraft:overworld run kill @e[type=!minecraft:player,tag=dl_story_ch1_foe]
execute in douluo:slaughter_city run kill @e[type=!minecraft:player,tag=dl_story_boss]
execute in douluo:slaughter_city run kill @e[type=!minecraft:player,tag=dl_story_boss_model]
execute in douluo:scarlet_altar run kill @e[type=!minecraft:player,tag=dl_story_boss]
execute in douluo:scarlet_altar run kill @e[type=!minecraft:player,tag=dl_story_boss_model]
execute in douluo:scarlet_altar run kill @e[type=!minecraft:player,tag=dl_story_tentacle]
tellraw @s {"text":"===== 主线《蚀魂暗线》已重置 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"所有阶段、分支选择、结局、临时标签、调查进度、营地/Boss 实体已清空；可以重新从第一章开始。","color":"gray","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]