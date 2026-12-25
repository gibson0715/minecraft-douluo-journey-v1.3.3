execute unless score @s dl_story matches 0 run function douluo:gameplay/storyline/already_started
execute if score @s dl_story matches 0 run tellraw @s {"text":"===== 老杰克 · 圣魂村村长 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 0 run tellraw @s {"text":"老杰克望着村口的老树，叹了口气：“去吧。别让那封信白流了血。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 0 run function douluo:gameplay/storyline/start_apply
