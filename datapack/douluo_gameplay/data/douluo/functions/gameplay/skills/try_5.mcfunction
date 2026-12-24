execute if score @s dl_cd_skill5 matches 1.. run title @s actionbar {"text":"魂技尚在冷却……","italic":false,"color":"gray"}
execute if score @s dl_cd_skill5 matches ..0 if score @s dl_mana matches ..35 run title @s actionbar {"text":"魂力不足（需要 36 点），无法施展魂技。","italic":false,"color":"red"}
execute if score @s dl_cd_skill5 matches ..0 if score @s dl_mana matches 36.. run function douluo:gameplay/skills/fire_5
