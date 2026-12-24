kill @e[type=minecraft:snowball,distance=..5,sort=nearest,limit=1]
execute unless score @s dl_awakened matches 1 run function douluo:gameplay/items/refund/common_power_potion
execute unless score @s dl_awakened matches 1 run tellraw @s {"text":"你尚未觉醒武魂，无法炼化魂力药剂。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 run function douluo:gameplay/items/use_power_potion
