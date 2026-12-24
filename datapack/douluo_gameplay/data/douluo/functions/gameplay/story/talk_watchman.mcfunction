tellraw @s {"text":"===== 诺丁守夜人 · 霍安 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"霍安把灯笼调暗了些：“夜还长，说吧。”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 0..1 run tellraw @s {"text":"“我这儿只有夜风和巡更的梆子声。有正事再来找我。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 2 if entity @s[tag=!dl_story_letter_shown] run tellraw @s {"text":"“你怀里那封信……拿出来我看看。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 2 if entity @s[tag=!dl_story_letter_shown] run tellraw @s [{"text":"[把染血密函交给霍安解读]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 203"},"hoverEvent":{"action":"show_text","contents":{"text":"解读染血密函上的暗号","italic":false}}}]
execute if score @s dl_story matches 2 if entity @s[tag=dl_story_letter_shown] if score @s dl_story_choice1 matches 0 run tellraw @s {"text":"“抄本在你手里。想好了交给谁，就点下面的选择。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 2 if entity @s[tag=dl_story_letter_shown] if score @s dl_story_choice1 matches 0 run function douluo:gameplay/storyline/choice1_menu
execute if score @s dl_story matches 2 if score @s dl_story_choice1 matches 1.. run tellraw @s {"text":"“抄本已经交出去了，别回头。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story_choice1 matches 1 if score @s dl_story matches 3.. run tellraw @s {"text":"“史莱克的门卫老周嘴严，抄本交给他们不会走漏风声。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story_choice1 matches 2 if score @s dl_story matches 3.. run tellraw @s {"text":"“武魂城档案库……希望沈墨那小子还活着。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story_choice1 matches 3 if score @s dl_story matches 3.. run tellraw @s {"text":"“抄本留自己手里，胆子不小。那就别让它离开你的视线。”","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 3..14 run tellraw @s {"text":"“记住，名单上最危险的不是黑袍人，是那些藏在白衣后面的人。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 15 run tellraw @s {"text":"“灯火没灭，说明你走对了。”","color":"yellow","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
