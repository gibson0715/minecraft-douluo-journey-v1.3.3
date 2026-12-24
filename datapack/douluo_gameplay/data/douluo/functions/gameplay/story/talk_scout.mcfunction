tellraw @s {"text":"===== 极北雪原斥候 · 白霜 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"白霜呵出一口白雾，把雪镜推到额头上：“这里离冰帝的领地不远，别乱跑。”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 0..6 run tellraw @s {"text":"“雪原最近有黑袍人的脚印往南去了。等你查到星斗湖，再来问我。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 7.. unless entity @s[tag=dl_gift_story_ice] run tellraw @s {"text":"“往南去天斗城的话，带点补给。北边的规矩，活着比什么都重要。”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 7.. unless entity @s[tag=dl_gift_story_ice] run tellraw @s [{"text":"[领取白霜的雪原补给]","color":"white","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 229"},"hoverEvent":{"action":"show_text","contents":{"text":"仅主线推进到第三章后可领取","italic":false}}}]
execute if score @s dl_story matches 7.. if entity @s[tag=dl_gift_story_ice] run tellraw @s {"text":"“补给省着点用。雪原的夜里，可没人给你送第二包。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 15 run tellraw @s {"text":"“风雪停了。你也该继续往前走了。”","color":"yellow","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
