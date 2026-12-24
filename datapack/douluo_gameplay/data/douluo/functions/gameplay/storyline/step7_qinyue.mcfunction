execute unless score @s dl_story matches 7 run tellraw @s {"text":"秦岳按着刀柄，目光扫过城门口，没有多说什么。","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 7 run tellraw @s {"text":"===== 天斗禁卫统领 · 秦岳 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 7 run tellraw @s {"text":"秦岳接过石伯的木牌，又听你说完星斗湖的黑井，眼神冷了下来。","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 7 run tellraw @s {"text":"“我查到一批来路不明的药草，都进了七宝琉璃宗的药庐。药庐的侍女青禾是我安插的眼线，她会告诉你那批货究竟藏着什么。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 7 run tellraw @s {"text":"“天斗皇室不便直接插手宗门事务，你以自由魂师的身份去，反而更稳妥。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 7 run scoreboard players set @s dl_story_clue 0
execute if score @s dl_story matches 7 run scoreboard players set @s dl_story 8
execute if score @s dl_story matches 8 run title @s actionbar {"text":"前往七宝药庐 · 寻找青禾","color":"gold"}
execute if score @s dl_story matches 8 run tellraw @s {"text":"【任务】前往七宝琉璃宗药庐，找侍女·青禾（坐标约 598, 84, -1693）。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 8 run tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
