execute unless score @s dl_awakened matches 1 run tellraw @s {"text":"你尚未觉醒武魂，请先到圣魂村右键「武魂觉醒师」觉醒。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 if score @s dl_cd_meditate matches 1.. run title @s actionbar {"text":"气息尚未平复，稍后再修炼……","italic":false,"color":"gray"}
execute if score @s dl_awakened matches 1 if score @s dl_cd_meditate matches ..0 run function douluo:gameplay/meditate/do
