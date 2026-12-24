execute unless score @s dl_awakened matches 1 run tellraw @s {"text":"你尚未觉醒武魂，无法施展魂技。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 unless score @s dl_rings matches 2.. run tellraw @s {"text":"尚未吸收第二魂环，无法施展第二魂技。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 if score @s dl_rings matches 2.. run function douluo:gameplay/skills/try_2
