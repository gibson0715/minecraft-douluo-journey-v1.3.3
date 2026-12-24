tellraw @s {"text":"===== 教皇殿扫地老仆 · 陈伯 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"陈伯不紧不慢地扫着台阶：“年轻人，走路轻些，别惊了殿里的贵人。”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 0..9 run tellraw @s {"text":"“教皇殿的灰尘，扫了四十年也扫不干净。你若有心，先去武魂城档案库问问沈墨吧。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 10 if entity @s[tag=!dl_story_chenbo_heard] run tellraw @s [{"text":"[请陈伯说出教皇殿里的真相]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 216"},"hoverEvent":{"action":"show_text","contents":{"text":"听陈伯揭示蚀魂计划的真相","italic":false}}}]
execute if score @s dl_story matches 11 if score @s dl_story_path matches 0 run tellraw @s {"text":"“路已经摆在面前。选吧。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 11 if score @s dl_story_path matches 0 run function douluo:gameplay/storyline/choice_path_menu
execute if score @s dl_story matches 12..14 if score @s dl_story_path matches 1 run tellraw @s {"text":"“史莱克的人已经收到信了。去吧，孩子，别让夜溟跑回教皇殿。”","color":"green","bold":false,"italic":false}
execute if score @s dl_story matches 12..14 if score @s dl_story_path matches 2 run tellraw @s {"text":"“腰牌收好。从里面扳倒他们，比从外面砸门更难，也更彻底。”","color":"aqua","bold":false,"italic":false}
execute if score @s dl_story matches 12..14 if score @s dl_story_path matches 3 run tellraw @s {"text":"“影七会帮你，但杀戮之都从不做亏本买卖。自己留神。”","color":"red","bold":false,"italic":false}
execute if score @s dl_story matches 12..14 if score @s dl_story_path matches 4 run tellraw @s {"text":"“独行的人，连影子都会背叛。可你偏要走这条路……那就走到底。”","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 15 run tellraw @s {"text":"“扫了四十年地，今天总算看见殿里的灰尘被扫出去一次。”","color":"yellow","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
