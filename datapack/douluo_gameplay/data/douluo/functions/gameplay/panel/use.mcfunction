execute unless score @s dl_awakened matches 1 run tellraw @s {"text":"你尚未觉醒武魂。请到圣魂村右键「武魂觉醒师」开始觉醒。","italic":false,"color":"yellow"}
execute if score @s dl_awakened matches 1 run function douluo:gameplay/panel/dispatch
