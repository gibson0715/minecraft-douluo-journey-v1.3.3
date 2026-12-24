execute unless score @s dl_story matches 2 run tellraw @s {"text":"这个选择已经错过了时机。","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 2 if score @s dl_story_choice1 matches 0 run tellraw @s {"text":"===== 寄往武魂城 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 2 if score @s dl_story_choice1 matches 0 run tellraw @s {"text":"你托信得过的商队把抄本寄往武魂城档案库，收件人写着沈墨。也许武魂殿里，并非人人都是黑袍人的同谋。","color":"aqua","bold":false,"italic":false}
execute if score @s dl_story matches 2 if score @s dl_story_choice1 matches 0 run tellraw @s {"text":"【获得】金魂币 30、魂力药剂 ×1","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 2 if score @s dl_story_choice1 matches 0 run scoreboard players add @s dl_gold 30
execute if score @s dl_story matches 2 if score @s dl_story_choice1 matches 0 run give @s minecraft:snowball{CustomModelData:2214,display:{Name:'{"text":"魂力药剂","italic":false,"color":"aqua"}',Lore:['{"text":"右键饮下：获得 10 点修为（受魂环等级上限限制）","italic":false,"color":"gray"}']}} 1
execute if score @s dl_story matches 2 if score @s dl_story_choice1 matches 0 run scoreboard players set @s dl_story 3
execute if score @s dl_story matches 3 if score @s dl_story_choice1 matches 0 run scoreboard players set @s dl_story_choice1 2
execute if score @s dl_story matches 3 if score @s dl_story_choice1 matches 2 run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.7 1.2
execute if score @s dl_story matches 3 if score @s dl_story_choice1 matches 2 run title @s actionbar {"text":"第二章 · 星湖异动","color":"gold"}
execute if score @s dl_story matches 3 if score @s dl_story_choice1 matches 2 run tellraw @s {"text":"===== 第二章 · 星湖异动 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 3 if score @s dl_story_choice1 matches 2 run tellraw @s {"text":"【任务】去星斗大森林旁的星斗小镇，找采药姑娘·阿萝（坐标约 714, 67, -56）。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 3 if score @s dl_story_choice1 matches 2 run tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
