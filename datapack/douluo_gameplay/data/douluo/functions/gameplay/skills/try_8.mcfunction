execute if score @s dl_cd_skill8 matches 1.. run title @s actionbar {"text":"魂技尚在冷却……","italic":false,"color":"gray"}
execute if score @s dl_cd_skill8 matches ..0 if score @s dl_mana matches ..61 run title @s actionbar {"text":"魂力不足（需要 62 点），无法施展魂技。","italic":false,"color":"red"}
execute if score @s dl_cd_skill8 matches ..0 if score @s dl_mana matches 62.. run function douluo:gameplay/skills/fire_8
