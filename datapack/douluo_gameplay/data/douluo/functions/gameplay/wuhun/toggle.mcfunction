execute unless score @s dl_awakened matches 1 run title @s actionbar {"text":"你尚未觉醒武魂，请先到圣魂村右键「武魂觉醒师」觉醒。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 if entity @s[tag=dl_wuhun_on] run tag @s add dl_wuhun_toggling
execute if score @s dl_awakened matches 1 unless entity @s[tag=dl_wuhun_toggling] run function douluo:gameplay/wuhun/on
execute if entity @s[tag=dl_wuhun_toggling] run function douluo:gameplay/wuhun/off
execute if entity @s[tag=dl_wuhun_toggling] run tag @s remove dl_wuhun_toggling