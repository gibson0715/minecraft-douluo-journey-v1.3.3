tag @s add dl_possessing
tag @s remove dl_weapon_on
tag @s remove dl_weapon_w1
tag @s remove dl_weapon_w5
tag @s add dl_wuhun_on
advancement grant @s only douluo:gameplay/possess
playsound douluo:possess master @a ~ ~ ~ 0.9 1.0
particle minecraft:end_rod ~ ~1 ~ 1.2 1.5 1.2 0.08 40
particle minecraft:totem_of_undying ~ ~1 ~ 1.0 1.2 1.0 0.15 40
function douluo:gameplay/wuhun/buff
title @s title {"text":"武 魂 附 体","italic":false,"color":"gold","bold":true}
title @s subtitle {"text":"蓝电霸王龙 · 附体","italic":false,"color":"yellow"}
title @s times 5 30 10
title @s actionbar {"text":"已附体『蓝电霸王龙』 · 再按 ","italic":false,"color":"gold","extra":[{"keybind":"key.douluoui.wuhun"},{"text":" 收回武魂"}]}
