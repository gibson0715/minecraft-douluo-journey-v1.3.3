tellraw @s {"text":"===== 酒馆老板·血玛丽 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"“欢迎来到血腥玛丽酒馆。金魂币在这镇上，比命还硬。”","color":"white","bold":false,"italic":false}
tellraw @s {"text":"【血腥玛丽】1 枚金魂币一杯；在酒馆内饮下即可进入杀戮之都。","color":"yellow","bold":false,"italic":false}
tellraw @s [{"text":"[用 1 枚金魂币换一杯血腥玛丽]","color":"gold","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 226"},"hoverEvent":{"action":"show_text","contents":{"text":"消耗 1 枚金魂币（雪球 CMD 2201）兑换 1 杯血腥玛丽","italic":false}}}]
execute if score @s dl_story matches 0 run tellraw @s {"text":"血玛丽压低声音：“圣魂村最近来了个带血信的外乡人。你身上有魂师的味儿，去看看吧。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 0 run tellraw @s [{"text":"[听血玛丽讲血信的传闻（开启主线）]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 201"},"hoverEvent":{"action":"show_text","contents":{"text":"开启主线《蚀魂暗线》第一章","italic":false}}}]
execute if score @s dl_story matches 1..2 run tellraw @s {"text":"“信往北边去了。圣魂村的阿七、诺丁城的守夜人霍安……这条路可不好走。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 3..6 run tellraw @s {"text":"“星斗大森林湖边最近不太平，黑袍人把魂兽都惊跑了。阿萝那丫头应该知道点什么。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 7..10 run tellraw @s {"text":"“天斗城和武魂城都在查同一件事。记住，血酒能暖身子，却暖不了人心。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 11 run tellraw @s {"text":"“路是自己选的。选哪条都不容易——想好了，再来喝一杯。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 12..14 run tellraw @s {"text":"“影七在黑市等你了。推开那扇暗门之前，把该问的都问清楚。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story_end matches 1 run tellraw @s {"text":"“破晓了……酒馆里很多年没见过这么亮的早晨。第一杯算我的。”","color":"green","bold":false,"italic":false}
execute if score @s dl_story_end matches 2 run tellraw @s {"text":"“武魂城换了新规矩，连我这儿的酒钱都涨了。不过你的那一杯，还是老价钱。”","color":"aqua","bold":false,"italic":false}
execute if score @s dl_story_end matches 3 run tellraw @s {"text":"“修罗之王？呵……坐吧，这杯酒不掺水。”","color":"dark_red","bold":false,"italic":false}
execute if score @s dl_story_end matches 4 run tellraw @s {"text":"“自由魂师？这年头，敢这么活着的人不多了。喝完这杯，想去哪就去哪。”","color":"yellow","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
