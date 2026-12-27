scoreboard players set @s dl_tmp_q 3
execute unless score @s dl_awakened matches 1 run tellraw @s {"text":"[[DLN]]你尚未觉醒武魂，无法吸收魂环。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 if score @s dl_rings matches 9.. run tellraw @s {"text":"[[DLN]]你的九个魂环位已满，无法继续吸收。","italic":false,"color":"gold"}
execute if score @s dl_awakened matches 1 unless score @s dl_rings matches 9.. run function douluo:gameplay/ring/check
execute unless score @s dl_awakened matches 1 run function douluo:gameplay/ring/return_ring
execute if score @s dl_awakened matches 1 if score @s dl_rings matches 9.. run function douluo:gameplay/ring/return_ring
