tellraw @s {"text":"===== 七宝药庐侍女 · 青禾 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"青禾把药杵放下，轻声问：“客人是来抓药，还是来打听事？”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 0..7 run tellraw @s {"text":"“药庐重地，闲人勿近。若有事，请先去天斗城找秦统领。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 8 if entity @s[tag=!dl_story_pharmacy_done] run tellraw @s {"text":"“药庐周围最近总有人窥探……你先帮我右键查清附近 3 处痕迹，再处理跟来的蚀魂执事，别打草惊蛇。”","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 8 if entity @s[tag=dl_story_pharmacy_done] if entity @s[tag=!dl_story_qinghe_heard] run tellraw @s [{"text":"[听青禾讲药庐失窃案]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 211"},"hoverEvent":{"action":"show_text","contents":{"text":"了解凝魂露失窃与蚀魂计划的关联","italic":false}}}]
execute if score @s dl_story matches 8 if entity @s[tag=dl_story_qinghe_heard] if score @s dl_story_choice2 matches 0 run tellraw @s {"text":"青禾把证据摆在桌上：“交给谁，由你决定。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 8 if entity @s[tag=dl_story_qinghe_heard] if score @s dl_story_choice2 matches 0 run function douluo:gameplay/storyline/choice2_menu
execute if score @s dl_story_choice2 matches 1 if score @s dl_story matches 9.. run tellraw @s {"text":"“证据到了皇室手里，秦统领就能名正言顺地查案了。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story_choice2 matches 2 if score @s dl_story matches 9.. run tellraw @s {"text":"“宗门自查……希望宁宗主能顶住压力。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story_choice2 matches 3 if score @s dl_story matches 9.. run tellraw @s {"text":"“证据烧了，他们暂时不会提防你。可我心里总不踏实。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 15 run tellraw @s {"text":"“药庐的凝魂露又能正常出售了。谢谢你，自由魂师。”","color":"yellow","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
