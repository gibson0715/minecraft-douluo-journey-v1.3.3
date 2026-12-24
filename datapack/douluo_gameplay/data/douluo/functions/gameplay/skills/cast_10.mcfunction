execute unless score @s dl_awakened matches 1 run tellraw @s {"text":"你尚未觉醒武魂，无法施展魂技。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 unless score @s dl_god_skill matches 1 run tellraw @s {"text":"第十魂技·神技尚未解锁：需先完成神位考验并继承神位。","italic":false,"color":"gold"}
execute if score @s dl_awakened matches 1 if score @s dl_god_skill matches 1 run function douluo:gameplay/skills/try_10
