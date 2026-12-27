tag @s remove dl_weapon_on
tag @s remove dl_weapon_w1
tag @s remove dl_weapon_w5
tag @s add dl_wuhun_on
tag @s add dl_weapon_on
tag @s add dl_weapon_w5
advancement grant @s only douluo:gameplay/possess
playsound douluo:possess master @a ~ ~ ~ 0.9 1.0
particle minecraft:end_rod ~ ~1 ~ 1.0 1.2 1.0 0.08 30
function douluo:gameplay/wuhun/buff
title @s actionbar {"text":"『七杀剑』已凝聚于主手 · ","italic":false,"color":"gold","bold":true,"extra":[{"keybind":"key.attack"},{"text":"近战，再按 "},{"keybind":"key.douluoui.wuhun"},{"text":" 收回"}]}
