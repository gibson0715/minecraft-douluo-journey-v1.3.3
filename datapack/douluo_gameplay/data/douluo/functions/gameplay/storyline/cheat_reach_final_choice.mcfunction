execute in douluo:slaughter_city run kill @e[type=!minecraft:player,tag=dl_story_boss]
execute in douluo:slaughter_city run kill @e[type=!minecraft:player,tag=dl_story_boss_model]
tag @s remove dl_story_boss_fight
tag @s remove dl_story_clear_tag
tag @s remove dl_story_done
tag @s remove dl_story_end_1
tag @s remove dl_story_end_2
tag @s remove dl_story_end_3
tag @s remove dl_story_end_4
scoreboard players set @s dl_story_final 0
scoreboard players set @s dl_story_end 0
scoreboard players set @s dl_story 14
execute as @s run function douluo:gameplay/storyline/final_menu
tellraw @s {"text":"===== 已跳至终章抉择 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"已模拟击败蚀魂化身·夜溟，并清理 Boss 实体、重置最终选择与结局记录；直接在上方三选中作出最终决定。","color":"gray","bold":false,"italic":false}
tellraw @s {"text":"若尚未选过道路，请先重置后用正常流程在陈伯处选路（否则“摧毁魂核”会按结局④自由之魂结算）。","color":"yellow","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
