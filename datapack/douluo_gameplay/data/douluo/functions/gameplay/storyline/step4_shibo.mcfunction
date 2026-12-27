execute unless score @s dl_story matches 4..6 run tellraw @s {"text":"石伯正望着湖面，没有新的事要交代。","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 4 unless entity @s[tag=dl_story_lake_clues_done] run tellraw @s {"text":"===== 星斗湖 · 石伯 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 4 unless entity @s[tag=dl_story_lake_clues_done] run tellraw @s {"text":"石伯用烟杆指了指湖岸四周：“别急着打草惊蛇。先看看湖边三处可疑痕迹——灰烬、黑布、车辙，查清了几处营地再回来。”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 4 unless entity @s[tag=dl_story_lake_clues_done] run tellraw @s {"text":"【任务】在星斗湖边","color":"yellow","bold":false,"italic":false,"extra":[{"keybind":"key.use"},{"text":"调查 3 处线索，再回石伯处。"}]}
execute if score @s dl_story matches 4 if entity @s[tag=dl_story_lake_clues_done] run tellraw @s {"text":"===== 星斗湖 · 石伯 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 4 if entity @s[tag=dl_story_lake_clues_done] run tellraw @s {"text":"石伯听完你的回报，磕了磕烟杆：“三处营地，一处比一处凶。最后那处还藏着个蚀魂执事——把他们全拔了。”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 4 if entity @s[tag=dl_story_lake_clues_done] run scoreboard players set @s dl_story 5
execute if score @s dl_story matches 4 if entity @s[tag=dl_story_lake_clues_done] run scoreboard players set @s dl_story_camp_wave 0
execute if score @s dl_story matches 5 run tellraw @s {"text":"===== 湖畔蚀魂营地（三处） =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 5 run tellraw @s {"text":"【任务】依次清剿三处湖畔蚀魂营地：前两处为蚀魂卫哨点，第三处将有精英蚀魂执事坐镇。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 5 run tellraw @s [{"text":"[开始清剿第一处湖畔营地]","color":"red","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 209"},"hoverEvent":{"action":"show_text","contents":{"text":"在星斗湖畔召集第一处营地战斗","italic":false}}}]
execute if score @s dl_story matches 6 run tellraw @s {"text":"===== 星斗湖 · 复命 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 6 run tellraw @s {"text":"石伯看了看你衣角的焦痕，难得露出一丝笑：“三处营地都清了？干得漂亮。那口黑井我已经封了，里面有半张没烧完的转运单——下一站，天斗城。”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 6 run tellraw @s {"text":"石伯：“天斗禁卫统领秦岳正在暗中查这件事。拿着这块木牌去见他，他会信的。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 6 run scoreboard players add @s dl_gold 25
execute if score @s dl_story matches 6 run give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 1
execute if score @s dl_story matches 6 run tellraw @s {"text":"【获得】金魂币 25、魂环结晶 ×1","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 6 run scoreboard players set @s dl_story 7
execute if score @s dl_story matches 7 run title @s actionbar {"text":"第三章 · 天斗暗潮","color":"gold"}
execute if score @s dl_story matches 7 run tellraw @s {"text":"===== 第三章 · 天斗暗潮 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 7 run tellraw @s {"text":"【任务】前往天斗城，找禁卫统领·秦岳（坐标约 1353, 72, -1680）。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 7 run tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
