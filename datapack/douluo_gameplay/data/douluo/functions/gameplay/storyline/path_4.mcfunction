execute unless score @s dl_story matches 11 run tellraw @s {"text":"道路已经选定，无法更改。","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 11 if score @s dl_story_path matches 0 run tellraw @s {"text":"===== 道路 · 独行 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 11 if score @s dl_story_path matches 0 run tellraw @s {"text":"你决定独自走完这条路。陈伯看了你很久，最后只是把扫帚靠回墙边：“去吧，孩子。”","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 11 if score @s dl_story_path matches 0 run scoreboard players set @s dl_story_path 4
execute if score @s dl_story matches 11 if score @s dl_story_path matches 4 run scoreboard players set @s dl_story_shards 0
execute if score @s dl_story matches 11 if score @s dl_story_path matches 4 run scoreboard players set @s dl_story_clue 0
execute if score @s dl_story matches 11 if score @s dl_story_path matches 4 run tag @s remove dl_story_shards_done
execute if score @s dl_story matches 11 if score @s dl_story_path matches 4 run scoreboard players set @s dl_story 12
execute if score @s dl_story matches 12 if score @s dl_story_path matches 4 run scoreboard players add @s dl_gold 20
execute if score @s dl_story matches 12 if score @s dl_story_path matches 4 run give @s minecraft:snowball{CustomModelData:2215,display:{Name:'{"text":"疗伤药","italic":false,"color":"red"}',Lore:['{"text":"右键饮下：恢复大量生命并清除中毒与凋零","italic":false,"color":"gray"}']}} 1
execute if score @s dl_story matches 12 if score @s dl_story_path matches 4 run title @s actionbar {"text":"终章 · 腥红之核","color":"red"}
execute if score @s dl_story matches 12 if score @s dl_story_path matches 4 run tellraw @s {"text":"===== 终章 · 腥红之核 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 12 if score @s dl_story_path matches 4 run tellraw @s {"text":"【任务】前往杀戮之都黑市，找密探·影七（坐标约 -244, 40, 257）。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 12 if score @s dl_story_path matches 4 run tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
