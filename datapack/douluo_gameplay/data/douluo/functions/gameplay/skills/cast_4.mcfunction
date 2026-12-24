execute unless score @s dl_awakened matches 1 run tellraw @s {"text":"你尚未觉醒武魂，无法施展魂技。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 unless score @s dl_rings matches 4.. run tellraw @s {"text":"尚未吸收第四魂环，无法施展第四魂技。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 if score @s dl_rings matches 4.. run function douluo:gameplay/skills/try_4
