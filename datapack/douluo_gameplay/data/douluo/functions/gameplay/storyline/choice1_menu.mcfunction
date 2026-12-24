tellraw @s {"text":"===== 霍安 · 密函抄本 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"霍安把密函凑近灯火，密密麻麻的暗鳞名单在桌上摊开。他抬头看你：","color":"white","bold":false,"italic":false}
tellraw @s {"text":"“我连夜抄了一份副本。原本我留着，抄本你带出去——你打算把它交给谁？”","color":"gray","bold":false,"italic":false}
tellraw @s {"text":"这个选择会永久生效，并影响后续 NPC 的态度、额外赠与和终章结局。","color":"dark_gray","bold":false,"italic":false}
tellraw @s [{"text":"[交给史莱克学院（门卫老周转交弗兰德）]","color":"green","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 204"},"hoverEvent":{"action":"show_text","contents":{"text":"史莱克将记住你的选择","italic":false}}}]
tellraw @s [{"text":"[寄往武魂城档案库（收件人沈墨）]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 205"},"hoverEvent":{"action":"show_text","contents":{"text":"武魂殿内也并非人人同流合污","italic":false}}}]
tellraw @s [{"text":"[留在自己手里，谁也不信]","color":"yellow","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 206"},"hoverEvent":{"action":"show_text","contents":{"text":"只信自己的拳头和脑子","italic":false}}}]
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
