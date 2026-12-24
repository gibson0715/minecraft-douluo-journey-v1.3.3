kill @e[type=minecraft:snowball,distance=..5,sort=nearest,limit=1]
execute if score @s dl_bone matches 1 run function douluo:gameplay/items/refund/cmd_2222
execute if score @s dl_bone matches 1 run tellraw @s {"text":"你已经融合过一块魂骨，无法再融合第二块。","italic":false,"color":"yellow"}
execute unless score @s dl_bone matches 1 run function douluo:gameplay/items/equip_soulbone
