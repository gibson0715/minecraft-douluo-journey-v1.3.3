execute unless score @s dl_awakened matches 1 run tellraw @s {"text":"你尚未觉醒武魂，无法施展魂技。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 unless score @s dl_rings matches 7.. run tellraw @s {"text":"尚未满足条件：第七魂环，无法施展第七魂技。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 if score @s dl_rings matches 7.. if score @s dl_ring7 matches 1.. run function douluo:gameplay/skills/try_7
execute if score @s dl_rings matches 7.. unless score @s dl_ring7 matches 1.. run tellraw @s {"text":"第七魂环未吸收完成，暂时无法施展真身。","color":"red"}
