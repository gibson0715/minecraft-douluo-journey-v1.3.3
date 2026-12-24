execute unless score @s dl_story matches 9 run tellraw @s {"text":"沈墨推了推眼镜，继续整理卷宗。","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 9 if entity @s[tag=!dl_story_archive_done] run tellraw @s {"text":"沈墨头也不抬地低声说：“蚀魂计划的原始卷宗被拆成三卷藏在档案库四周。先找齐三卷，再解决跟来的暗哨——别惊动教皇殿。”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 9 if entity @s[tag=!dl_story_archive_done] run tellraw @s {"text":"【任务】在武魂城档案库周围右键寻找 3 卷蚀魂卷宗，击退 2 名档案库守卫后，再回沈墨处。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 9 if entity @s[tag=dl_story_archive_done] run tellraw @s {"text":"===== 武魂城档案官 · 沈墨 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 9 if entity @s[tag=dl_story_archive_done] run tellraw @s {"text":"沈墨把三卷封存档案拼在一起，声音低得几乎听不见：“蚀魂计划确实在教皇殿内务府名下，卷宗编号和霍安解出的暗号完全对得上。”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 9 if entity @s[tag=dl_story_archive_done] run tellraw @s {"text":"“但这份卷宗只有教皇殿里的人能调阅。扫地老仆陈伯在殿里待了四十年，他什么都知道。你去找他，别惊动比比东。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 9 if entity @s[tag=dl_story_archive_done] run scoreboard players set @s dl_story_clue 0
execute if score @s dl_story matches 9 if entity @s[tag=dl_story_archive_done] run scoreboard players set @s dl_story 10
execute if score @s dl_story matches 10 run title @s actionbar {"text":"前往教皇殿 · 寻找陈伯","color":"gold"}
execute if score @s dl_story matches 10 run tellraw @s {"text":"【任务】前往武魂城教皇殿，找扫地老仆·陈伯（坐标约 3589, 101, 896）。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 10 run tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
