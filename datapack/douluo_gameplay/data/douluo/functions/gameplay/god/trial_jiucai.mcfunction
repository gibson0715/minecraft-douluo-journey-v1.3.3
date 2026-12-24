execute unless score @s dl_awakened matches 1 run tellraw @s {"text":"你尚未觉醒武魂。","italic":false,"color":"red"}
execute if score @s dl_god_done matches 1 run tellraw @s {"text":"你已继承神位，无法再接受其他神位考验。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 if score @s dl_god_done matches 0 unless score @s dl_power matches 90.. run tellraw @s {"text":"九彩神女考验需要魂力达到 90 级。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 if score @s dl_god_done matches 0 if score @s dl_power matches 90.. unless score @s dl_rings matches 9.. run tellraw @s {"text":"九彩神女考验需要九环圆满（吸收九枚魂环）。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 if score @s dl_god_done matches 0 if score @s dl_power matches 90.. if score @s dl_rings matches 9.. run function douluo:gameplay/god/try_jiucai
