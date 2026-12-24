tag @s add dl_possessing
tag @s remove dl_weapon_on
tag @s remove dl_weapon_w1
tag @s remove dl_weapon_w5
tag @s add dl_wuhun_on
effect give @s minecraft:invisibility infinite 0 true
advancement grant @s only douluo:gameplay/possess
playsound douluo:possess master @a ~ ~ ~ 0.9 1.0
particle minecraft:end_rod ~ ~1 ~ 1.2 1.5 1.2 0.08 40
particle minecraft:totem_of_undying ~ ~1 ~ 1.0 1.2 1.0 0.15 40
function douluo:gameplay/wuhun/buff
execute at @s if score @s dl_pid matches 1 run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_1,distance=..10]
execute at @s if score @s dl_pid matches 2 run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_2,distance=..10]
execute at @s if score @s dl_pid matches 3 run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_3,distance=..10]
execute at @s if score @s dl_pid matches 4 run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_4,distance=..10]
execute at @s if score @s dl_pid matches 5 run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_5,distance=..10]
execute at @s if score @s dl_pid matches 6 run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_6,distance=..10]
execute at @s if score @s dl_pid matches 7 run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_7,distance=..10]
execute at @s if score @s dl_pid matches 8 run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_8,distance=..10]
function douluo:gameplay/wuhun/model_w2
title @s title {"text":"武 魂 降 临","italic":false,"color":"gold","bold":true}
title @s subtitle {"text":"蓝电霸王龙 · 变身","italic":false,"color":"yellow"}
title @s times 5 30 10
title @s actionbar {"text":"已变身『蓝电霸王龙』 · 再按 G 收回武魂","italic":false,"color":"gold"}
