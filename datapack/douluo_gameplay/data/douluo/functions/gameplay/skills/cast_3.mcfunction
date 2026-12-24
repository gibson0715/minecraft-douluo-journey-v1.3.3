execute unless score @s dl_awakened matches 1 run tellraw @s {"text":"你尚未觉醒武魂，无法施展魂技。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 unless score @s dl_rings matches 3.. run tellraw @s {"text":"尚未吸收第三魂环，无法施展第三魂技。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 if score @s dl_rings matches 3.. run function douluo:gameplay/skills/try_3
