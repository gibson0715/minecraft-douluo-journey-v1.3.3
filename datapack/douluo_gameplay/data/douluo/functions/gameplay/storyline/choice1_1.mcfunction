execute unless score @s dl_story matches 2 run tellraw @s {"text":"这个选择已经错过了时机。","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 2 if score @s dl_story_choice1 matches 0 run tellraw @s {"text":"===== 史莱克的回信 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 2 if score @s dl_story_choice1 matches 0 run tellraw @s {"text":"你把抄本卷进竹筒，交给了史莱克的门卫老周。老周沉着脸说：“弗兰德院长会记住这件事。史莱克，欠你一个人情。”","color":"green","bold":false,"italic":false}
execute if score @s dl_story matches 2 if score @s dl_story_choice1 matches 0 run tellraw @s {"text":"【获得】金魂币 30、疗伤药 ×1","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 2 if score @s dl_story_choice1 matches 0 run scoreboard players add @s dl_gold 30
execute if score @s dl_story matches 2 if score @s dl_story_choice1 matches 0 run give @s minecraft:snowball{CustomModelData:2215,display:{Name:'{"text":"疗伤药","italic":false,"color":"red"}',Lore:['{"text":"右键饮下：恢复大量生命并清除中毒与凋零","italic":false,"color":"gray"}']}} 1
execute if score @s dl_story matches 2 if score @s dl_story_choice1 matches 0 run scoreboard players set @s dl_story 3
execute if score @s dl_story matches 3 if score @s dl_story_choice1 matches 0 run scoreboard players set @s dl_story_choice1 1
execute if score @s dl_story matches 3 if score @s dl_story_choice1 matches 1 run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.7 1.2
execute if score @s dl_story matches 3 if score @s dl_story_choice1 matches 1 run title @s actionbar {"text":"第二章 · 星湖异动","color":"gold"}
execute if score @s dl_story matches 3 if score @s dl_story_choice1 matches 1 run tellraw @s {"text":"===== 第二章 · 星湖异动 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 3 if score @s dl_story_choice1 matches 1 run tellraw @s {"text":"【任务】去星斗大森林旁的星斗小镇，找采药姑娘·阿萝（坐标约 714, 67, -56）。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 3 if score @s dl_story_choice1 matches 1 run tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
