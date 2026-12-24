tellraw @s {"text":"===== 史莱克门卫 · 老周 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"老周抱臂站在门口，上下打量你：“史莱克不收怂包。有事说事。”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 3.. if score @s dl_story_choice1 matches 1 run tellraw @s {"text":"老周看到那卷抄本，神色郑重起来：“弗兰德院长会记住这件事。史莱克欠你一个人情。”","color":"green","bold":false,"italic":false}
execute if score @s dl_story matches 3.. if score @s dl_story_choice1 matches 1 unless entity @s[tag=dl_gift_story_shrek] run tellraw @s {"text":"“这个你拿着，别推辞。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 3.. if score @s dl_story_choice1 matches 1 unless entity @s[tag=dl_gift_story_shrek] run tellraw @s [{"text":"[领取史莱克的谢礼]","color":"green","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 227"},"hoverEvent":{"action":"show_text","contents":{"text":"仅选择“交给史莱克”后可领取","italic":false}}}]
execute if score @s dl_story matches 0..2 run tellraw @s {"text":"“史莱克的招生在城里，往里走。别在这儿堵门。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story_choice1 matches 0..2 if score @s dl_story matches 3.. run tellraw @s {"text":"“星斗大森林最近不太平，风头紧就少往深处跑。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 15 run tellraw @s {"text":"“路走完了？史莱克的大门永远向敢扛事的人开着。”","color":"yellow","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
