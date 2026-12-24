execute if score @s dl_cd_skill1 matches 1.. run title @s actionbar {"text":"魂技尚在冷却……","italic":false,"color":"gray"}
execute if score @s dl_cd_skill1 matches ..0 if score @s dl_mana matches ..7 run title @s actionbar {"text":"魂力不足（需要 8 点），无法施展魂技。","italic":false,"color":"red"}
execute if score @s dl_cd_skill1 matches ..0 if score @s dl_mana matches 8.. run function douluo:gameplay/skills/fire_1
