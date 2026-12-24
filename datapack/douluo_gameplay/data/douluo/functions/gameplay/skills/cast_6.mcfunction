execute unless score @s dl_awakened matches 1 run tellraw @s {"text":"你尚未觉醒武魂，无法施展魂技。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 unless score @s dl_rings matches 6.. run tellraw @s {"text":"尚未满足条件：第六魂环，无法施展第六魂技。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 if score @s dl_rings matches 6.. run function douluo:gameplay/skills/try_6
