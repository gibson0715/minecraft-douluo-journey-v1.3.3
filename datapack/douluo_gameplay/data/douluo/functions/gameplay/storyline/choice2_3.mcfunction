execute unless score @s dl_story matches 8 run tellraw @s {"text":"这个选择已经错过了时机。","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 8 if score @s dl_story_choice2 matches 0 run tellraw @s {"text":"===== 证据焚毁 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 8 if score @s dl_story_choice2 matches 0 run tellraw @s {"text":"你把失窃记录和残液一并烧了。青禾看着火光，轻声说：“这样他们就不会提防你了。”","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 8 if score @s dl_story_choice2 matches 0 run tellraw @s {"text":"【获得】金魂币 15","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 8 if score @s dl_story_choice2 matches 0 run scoreboard players add @s dl_gold 15
execute if score @s dl_story matches 8 if score @s dl_story_choice2 matches 0 run scoreboard players set @s dl_story_clue 0
execute if score @s dl_story matches 8 if score @s dl_story_choice2 matches 0 run scoreboard players set @s dl_story 9
execute if score @s dl_story matches 9 if score @s dl_story_choice2 matches 0 run scoreboard players set @s dl_story_choice2 3
execute if score @s dl_story matches 9 if score @s dl_story_choice2 matches 3 run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.7 1.2
execute if score @s dl_story matches 9 if score @s dl_story_choice2 matches 3 run title @s actionbar {"text":"第四章 · 教皇殿的阴影","color":"gold"}
execute if score @s dl_story matches 9 if score @s dl_story_choice2 matches 3 run tellraw @s {"text":"===== 第四章 · 教皇殿的阴影 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 9 if score @s dl_story_choice2 matches 3 run tellraw @s {"text":"【任务】前往武魂城，找档案官·沈墨（坐标约 3572, 72, 1046）。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 9 if score @s dl_story_choice2 matches 3 run tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
