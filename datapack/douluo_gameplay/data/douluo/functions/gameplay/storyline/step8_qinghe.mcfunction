execute unless score @s dl_story matches 8 run tellraw @s {"text":"青禾正低头整理药柜，似乎不便再多言。","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 8 if entity @s[tag=!dl_story_qinghe_heard] run tellraw @s {"text":"===== 七宝药庐 · 青禾 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 8 if entity @s[tag=!dl_story_qinghe_heard] run tellraw @s {"text":"青禾把一包药粉推到你面前，压低声音：“最近药庐失窃了三瓶‘凝魂露’，账册上却写着‘损耗’。我偷偷留了失窃记录和一瓶残液。”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 8 if entity @s[tag=!dl_story_qinghe_heard] run tellraw @s {"text":"“凝魂露能暂时剥离平民魂师的武魂。有人想用七宝琉璃宗的名义，把这件事嫁祸给宗门。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 8 if entity @s[tag=!dl_story_qinghe_heard] run tellraw @s {"text":"【任务更新】请选择药庐失窃证据的去向。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 8 if entity @s[tag=!dl_story_qinghe_heard] run tag @s add dl_story_qinghe_heard
execute if score @s dl_story matches 8 if score @s dl_story_choice2 matches 0 if entity @s[tag=dl_story_qinghe_heard] run function douluo:gameplay/storyline/choice2_menu
