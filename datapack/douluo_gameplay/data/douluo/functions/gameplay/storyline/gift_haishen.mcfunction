execute unless score @s dl_story matches 12.. run tellraw @s {"text":"海月轻轻摇头：“海灯还未到该亮的时候。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 12.. unless score @s dl_story_path matches 4 unless entity @s[tag=dl_gift_story_haishen] run tellraw @s {"text":"海月看着海灯：“你身上没有海神岛要等的人的气息。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 12.. if score @s dl_story_path matches 4 if entity @s[tag=dl_gift_story_haishen] run tellraw @s {"text":"海月：“海灯已经为你亮过一次。带着它的祝福，走你的路吧。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 12.. if score @s dl_story_path matches 4 unless entity @s[tag=dl_gift_story_haishen] run tellraw @s {"text":"===== 海神岛守灯巫女 · 海月 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 12.. if score @s dl_story_path matches 4 unless entity @s[tag=dl_gift_story_haishen] run tellraw @s {"text":"海月将一盏海灯举到你面前：“独行之人最容易被黑暗吞没。让这盏灯替你挡一次风浪吧。”","color":"aqua","bold":false,"italic":false}
execute if score @s dl_story matches 12.. if score @s dl_story_path matches 4 unless entity @s[tag=dl_gift_story_haishen] run tellraw @s {"text":"【获得】海神岛的祝福（抗性提升 IV、伤害吸收 IV，持续 120 秒）","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 12.. if score @s dl_story_path matches 4 unless entity @s[tag=dl_gift_story_haishen] run effect give @s minecraft:resistance 120 3 true
execute if score @s dl_story matches 12.. if score @s dl_story_path matches 4 unless entity @s[tag=dl_gift_story_haishen] run effect give @s minecraft:absorption 120 3 true
execute if score @s dl_story matches 12.. if score @s dl_story_path matches 4 unless entity @s[tag=dl_gift_story_haishen] run tag @s add dl_gift_story_haishen
execute if score @s dl_story matches 12.. if score @s dl_story_path matches 4 unless entity @s[tag=dl_gift_story_haishen] run playsound minecraft:block.conduit.activate master @s ~ ~ ~ 1 1
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
