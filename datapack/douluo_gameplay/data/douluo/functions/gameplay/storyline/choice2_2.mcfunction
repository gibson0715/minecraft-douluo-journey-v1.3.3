execute unless score @s dl_story matches 8 run tellraw @s {"text":"这个选择已经错过了时机。","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 8 if score @s dl_story_choice2 matches 0 run tellraw @s {"text":"===== 七宝琉璃宗自查 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 8 if score @s dl_story_choice2 matches 0 run tellraw @s {"text":"你把证据交还七宝琉璃宗。宁宗主沉默许久，派人送来一枚谢礼，也将失窃记录另抄了一份给武魂城。","color":"aqua","bold":false,"italic":false}
execute if score @s dl_story matches 8 if score @s dl_story_choice2 matches 0 run tellraw @s {"text":"【获得】疗伤药 ×1","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 8 if score @s dl_story_choice2 matches 0 run give @s minecraft:snowball{CustomModelData:2215,display:{Name:'{"text":"疗伤药","italic":false,"color":"red"}',Lore:['{"text":"右键饮下：恢复大量生命并清除中毒与凋零","italic":false,"color":"gray"}']}} 1
execute if score @s dl_story matches 8 if score @s dl_story_choice2 matches 0 run scoreboard players set @s dl_story_clue 0
execute if score @s dl_story matches 8 if score @s dl_story_choice2 matches 0 run scoreboard players set @s dl_story 9
execute if score @s dl_story matches 9 if score @s dl_story_choice2 matches 0 run scoreboard players set @s dl_story_choice2 2
execute if score @s dl_story matches 9 if score @s dl_story_choice2 matches 2 run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.7 1.2
execute if score @s dl_story matches 9 if score @s dl_story_choice2 matches 2 run title @s actionbar {"text":"第四章 · 教皇殿的阴影","color":"gold"}
execute if score @s dl_story matches 9 if score @s dl_story_choice2 matches 2 run tellraw @s {"text":"===== 第四章 · 教皇殿的阴影 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 9 if score @s dl_story_choice2 matches 2 run tellraw @s {"text":"【任务】前往武魂城，找档案官·沈墨（坐标约 3572, 72, 1046）。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 9 if score @s dl_story_choice2 matches 2 run tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
