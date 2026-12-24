tellraw @s {"text":"===== 星斗湖守林人 · 石伯 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"石伯坐在湖边的树桩上，慢慢磕了磕烟杆：“湖水藏不住事。”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 0..3 run tellraw @s {"text":"“湖边风大，没什么好看的。去找阿萝吧，她懂这林子的脾气。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 4 run tellraw @s [{"text":"[听石伯说明湖畔营地（接取清剿）]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 208"},"hoverEvent":{"action":"show_text","contents":{"text":"了解湖畔营地的 3 名蚀魂卫","italic":false}}}]
execute if score @s dl_story matches 5 run tellraw @s [{"text":"[清剿湖畔蚀魂营地（3 名蚀魂卫）]","color":"red","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 209"},"hoverEvent":{"action":"show_text","contents":{"text":"在星斗湖畔召集战斗","italic":false}}}]
execute if score @s dl_story matches 6 run tellraw @s [{"text":"[向石伯复命]","color":"green","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 208"},"hoverEvent":{"action":"show_text","contents":{"text":"完成清剿后领取线索与奖励","italic":false}}}]
execute if score @s dl_story matches 7.. run tellraw @s {"text":"“天斗城秦岳是我老友。替我把这桩事查到底。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 15 run tellraw @s {"text":"“星斗湖的水清了，你什么时候想回来坐坐都行。”","color":"yellow","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
