execute if score @s dl_awakened matches 1 run tellraw @s {"text":"你已经觉醒武魂。武魂终生不可更改。","italic":false,"color":"yellow"}
execute if score @s dl_awakened matches 1 run function douluo:gameplay/panel/use
execute unless score @s dl_awakened matches 1 run tellraw @s {"text":"武魂觉醒已取消聊天菜单与觉醒石：请到圣魂村右键「圣魂村·武魂觉醒师」，在弹出的觉醒界面选择方向并转动魂盘。","italic":false,"color":"aqua"}
