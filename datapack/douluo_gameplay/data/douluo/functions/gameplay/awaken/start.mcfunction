execute if score @s dl_awakened matches 1 run function douluo:gameplay/items/refund/common_awaken_stone
execute if score @s dl_awakened matches 1 run tellraw @s {"text":"你已经觉醒武魂。武魂终生不可更改。","italic":false,"color":"yellow"}
execute if score @s dl_awakened matches 1 run function douluo:gameplay/panel/use
execute unless score @s dl_awakened matches 1 run tag @s add dl_choosing
execute unless score @s dl_awakened matches 1 run function douluo:gameplay/awaken/menu
