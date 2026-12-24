tellraw @s {"text":"===== 星斗湖守林人 · 石伯 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"石伯坐在湖边的树桩上，慢慢磕了磕烟杆：“湖水藏不住事。”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 0..3 run tellraw @s {"text":"“湖边风大，没什么好看的。去找阿萝吧，她懂这林子的脾气。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 4 unless entity @s[tag=dl_story_lake_clues_done] run tellraw @s {"text":"“别急着动刀兵。先在湖边用右键查清 3 处痕迹——灰烬、黑布、车辙，查完再回来。”","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 4 if entity @s[tag=dl_story_lake_clues_done] run tellraw @s [{"text":"[交出湖畔线索，准备清剿三处营地]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 208"},"hoverEvent":{"action":"show_text","contents":{"text":"三处可疑痕迹已查明","italic":false}}}]
execute if score @s dl_story matches 5 run tellraw @s [{"text":"[开始清剿当前湖畔营地（共三处）]","color":"red","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 209"},"hoverEvent":{"action":"show_text","contents":{"text":"依次清剿三处营地，第三处有精英蚀魂执事","italic":false}}}]
execute if score @s dl_story matches 6 run tellraw @s [{"text":"[向石伯复命]","color":"green","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 208"},"hoverEvent":{"action":"show_text","contents":{"text":"完成清剿后领取线索与奖励","italic":false}}}]
execute if score @s dl_story matches 7.. run tellraw @s {"text":"“天斗城秦岳是我老友。替我把这桩事查到底。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 15 run tellraw @s {"text":"“星斗湖的水清了，你什么时候想回来坐坐都行。”","color":"yellow","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
