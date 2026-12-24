tellraw @s {"text":"===== 海神岛守灯巫女 · 海月 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"海月守着一盏长明海灯，灯火在无风的海夜里微微摇晃。","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 0..11 run tellraw @s {"text":"“海灯只为该亮的人亮。等你走完了该走的路，再来海神岛吧。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 12.. if score @s dl_story_path matches 1..3 run tellraw @s {"text":"“你的路不在这里。海灯照着你，但不会替你挡刀。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story_path matches 4 run function douluo:gameplay/storyline/gift_haishen
execute if score @s dl_story_end matches 4 run tellraw @s {"text":"“自由之魂。海灯会记得你，海神岛也会。”","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 15 if score @s dl_story_end matches 1..3 run tellraw @s {"text":"“你选了一条很重的路。愿海风替你分担一点。”","color":"aqua","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
