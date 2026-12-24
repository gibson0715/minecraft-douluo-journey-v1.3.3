execute unless score @s dl_story matches 5 run tag @s remove dl_story_clear_tag
execute if score @s dl_story matches 5 run tag @s remove dl_story_clear_tag
execute if score @s dl_story matches 5 if score @s dl_story_camp_wave matches ..2 run scoreboard players add @s dl_story_camp_wave 1
execute if score @s dl_story matches 5 if score @s dl_story_camp_wave matches 1..2 run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.7 1.2
execute if score @s dl_story matches 5 if score @s dl_story_camp_wave matches 1 run title @s actionbar {"text":"第一处营地已清剿 · 第二处营地伏兵来袭！","color":"gold"}
execute if score @s dl_story matches 5 if score @s dl_story_camp_wave matches 2 run title @s actionbar {"text":"第二处营地已清剿 · 第三处营地精英坐镇！","color":"red"}
execute if score @s dl_story matches 5 if score @s dl_story_camp_wave matches 1..2 run function douluo:gameplay/storyline/spawn_foes
execute if score @s dl_story matches 5 if score @s dl_story_camp_wave matches 3 run scoreboard players set @s dl_story 6
execute if score @s dl_story matches 6 run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.8 1.1
execute if score @s dl_story matches 6 run title @s actionbar {"text":"三处蚀魂营地已清剿 · 回石伯处复命","color":"gold"}
execute if score @s dl_story matches 6 run tellraw @s {"text":"三处蚀魂营地已全部清剿。回星斗湖向守林人·石伯复命。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 6 run scoreboard players add @s dl_gold 20
execute if score @s dl_story matches 6 run give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 1
execute if score @s dl_story matches 6 run tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
