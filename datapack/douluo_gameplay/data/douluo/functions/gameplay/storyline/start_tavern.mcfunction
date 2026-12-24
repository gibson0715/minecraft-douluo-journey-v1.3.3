execute unless score @s dl_story matches 0 run function douluo:gameplay/storyline/already_started
execute if score @s dl_story matches 0 run tellraw @s {"text":"血玛丽把擦好的酒杯往桌上一顿：“圣魂村最近来了个带血信的外乡人。你身上有魂师的味儿，去看看吧。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 0 run function douluo:gameplay/storyline/start_apply
