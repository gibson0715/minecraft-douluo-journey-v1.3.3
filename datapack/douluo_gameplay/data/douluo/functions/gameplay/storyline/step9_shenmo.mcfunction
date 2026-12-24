execute unless score @s dl_story matches 9 run tellraw @s {"text":"沈墨推了推眼镜，继续整理卷宗。","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 9 run tellraw @s {"text":"===== 武魂城档案官 · 沈墨 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 9 run tellraw @s {"text":"沈墨把一卷封存档案抽出来，声音低得几乎听不见：“蚀魂计划确实在教皇殿内务府名下，卷宗编号和霍安解出的暗号完全对得上。”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 9 run tellraw @s {"text":"“但这份卷宗只有教皇殿里的人能调阅。扫地老仆陈伯在殿里待了四十年，他什么都知道。你去找他，别惊动比比东。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 9 run scoreboard players set @s dl_story 10
execute if score @s dl_story matches 10 run title @s actionbar {"text":"前往教皇殿 · 寻找陈伯","color":"gold"}
execute if score @s dl_story matches 10 run tellraw @s {"text":"【任务】前往武魂城教皇殿，找扫地老仆·陈伯（坐标约 3589, 101, 896）。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 10 run tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
