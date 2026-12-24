tellraw @s {"text":"===== 天斗禁卫统领 · 秦岳 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"秦岳手按刀柄，铠甲在城门口铿锵作响：“天斗城不是撒野的地方。”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 0..6 run tellraw @s {"text":"“禁卫正在巡城。没有凭证，别挡道。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 7 run tellraw @s [{"text":"[交出石伯的木牌并说明来意]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 210"},"hoverEvent":{"action":"show_text","contents":{"text":"接到七宝药庐的线索","italic":false}}}]
execute if score @s dl_story matches 8.. run tellraw @s {"text":"“七宝药庐的侍女青禾是我的人。找到她，别惊动宗门长老。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 15 run tellraw @s {"text":"“天斗城欠你一份军功。以后有事，报我的名字。”","color":"yellow","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
