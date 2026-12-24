execute unless score @s dl_story matches 1 run tellraw @s {"text":"现在还不是处理血信的时候。","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 1 run tellraw @s {"text":"===== 染血密函 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 1 run tellraw @s {"text":"阿七靠在老树下，胸口缠着渗血的布条，一见你便抓住了你的手腕。","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 1 run tellraw @s {"text":"阿七：“这不是普通的追杀……他们穿白衣，却用着魂殿的秘法。名单上的人，都在诺丁、星斗、天斗和武魂城。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 1 run tellraw @s {"text":"他把一封封口染血的密函塞进你怀里：“去诺丁城，找守夜人霍安。只有他认得信上的暗号。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 1 run tellraw @s {"text":"【获得】染血密函（剧情物品，不占用背包）","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 1 run scoreboard players set @s dl_story 2
execute if score @s dl_story matches 2 run playsound minecraft:item.book.page_turn master @s ~ ~ ~ 1 1
execute if score @s dl_story matches 2 run title @s actionbar {"text":"第二章 · 暗鳞名单","color":"gold"}
execute if score @s dl_story matches 2 run tellraw @s {"text":"===== 第二章 · 暗鳞名单 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 2 run tellraw @s {"text":"【任务】带着染血密函，前往诺丁城寻找守夜人·霍安（坐标约 -2085, 68, 253）。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 2 run tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
