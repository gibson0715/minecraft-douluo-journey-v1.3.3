execute unless score @s dl_story matches 3 run tellraw @s {"text":"阿萝正低头分拣药草，似乎没有更多要说的了。","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 3 run tellraw @s {"text":"===== 采药姑娘 · 阿萝 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 3 run tellraw @s {"text":"阿萝抬起头，指尖还沾着草汁：“星斗湖最近的水不对劲。湖西岸半夜总有黑袍人进出，连魂兽都绕着走。”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 3 run tellraw @s {"text":"“守林人石伯就住在湖边。他认得那些人的脚印，也知道营地藏在哪里。你去找他，提我的名字就行。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 3 run tellraw @s {"text":"【获得】阿萝的草药包（进入星斗湖后口粮充足）","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 3 run scoreboard players set @s dl_story_clue 0
execute if score @s dl_story matches 3 run scoreboard players set @s dl_story 4
execute if score @s dl_story matches 4 run title @s actionbar {"text":"前往星斗湖 · 寻找石伯","color":"gold"}
execute if score @s dl_story matches 4 run tellraw @s {"text":"【任务】前往星斗湖，找守林人·石伯（坐标约 1966, 71, 424）。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 4 run tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
