scoreboard players set @s dl_story 0
scoreboard players set @s dl_story_choice1 0
scoreboard players set @s dl_story_choice2 0
scoreboard players set @s dl_story_path 0
scoreboard players set @s dl_story_final 0
scoreboard players set @s dl_story_end 0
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
execute in minecraft:overworld run kill @e[type=!minecraft:player,tag=dl_story_foe]
execute in douluo:slaughter_city run kill @e[type=!minecraft:player,tag=dl_story_boss]
execute in douluo:slaughter_city run kill @e[type=!minecraft:player,tag=dl_story_boss_model]
tellraw @s {"text":"===== 主线《蚀魂暗线》已重置 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"所有阶段、分支选择、结局、临时标签与营地/Boss 实体已清空；可以重新从第一章开始。","color":"gray","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
