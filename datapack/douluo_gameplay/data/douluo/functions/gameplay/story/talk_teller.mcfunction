tellraw @s {"text":"===== 索托说书人 · 柳三变 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"“客官，听一段书再走？今日讲的是武魂殿白衣下的黑影。”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 0..2 run tellraw @s {"text":"“血信出圣魂，暗鳞落诺丁。这书啊，才刚起了个头。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 3..6 run tellraw @s {"text":"“星斗湖畔芦苇荡，夜半黑井藏魂光。采药姑娘阿萝、守林人石伯，都是明白人。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 7..10 run tellraw @s {"text":"“天斗城头风紧，七宝药庐灯寒，武魂城里卷宗如山。台中老仆扫了四十年地，什么灰尘没见过？”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 11 run tellraw @s {"text":"“路有千条，命只一条。选哪条，都得自己走完。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 12..14 run tellraw @s {"text":"“黑市尽头血雾深，腥红魂核待归人。影七那小子，可不是好惹的。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 15 if score @s dl_story_end matches 1 run tellraw @s {"text":"“结局①破晓之盟：史莱克与唐门将蚀魂计划公之于众，底层魂师拿回了自己的魂力。好结局，好结局。”","color":"green","bold":false,"italic":false}
execute if score @s dl_story matches 15 if score @s dl_story_end matches 2 run tellraw @s {"text":"“结局②武魂新序：武魂殿换了新规矩，平民魂师也能登堂议事。说书人我头回觉得，这世道还有救。”","color":"aqua","bold":false,"italic":false}
execute if score @s dl_story matches 15 if score @s dl_story_end matches 3 run tellraw @s {"text":"“结局③修罗新王：魂核入体，血雾称臣。是王是魔？各位看官，且听下回分解。”","color":"dark_red","bold":false,"italic":false}
execute if score @s dl_story matches 15 if score @s dl_story_end matches 4 run tellraw @s {"text":"“结局④自由之魂：不归史莱克，不归武魂殿，也不归杀戮之都。天地辽阔，这才是自由魂师。”","color":"yellow","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
