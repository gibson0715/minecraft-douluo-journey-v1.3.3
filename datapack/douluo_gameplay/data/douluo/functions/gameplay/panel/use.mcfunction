execute unless score @s dl_awakened matches 1 run tellraw @s {"text":"你尚未觉醒武魂。右键武魂觉醒石开始觉醒。","italic":false,"color":"yellow"}
execute if score @s dl_awakened matches 1 run function douluo:gameplay/panel/dispatch
