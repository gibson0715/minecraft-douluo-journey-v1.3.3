# V1.4.1 双模式：收回武魂即退出战斗状态（恢复探索态 HUD 与物品交互）
scoreboard players set @s dl_combat 0
tag @s remove dl_wuhun_on
tag @s remove dl_weapon_on
tag @s remove dl_weapon_w1
tag @s remove dl_weapon_w2
tag @s remove dl_weapon_w3
tag @s remove dl_weapon_w4
tag @s remove dl_weapon_w5
tag @s remove dl_weapon_w6
tag @s remove dl_weapon_w7
tag @s remove dl_weapon_w8
tag @s remove dl_weapon_w9
tag @s remove dl_weapon_w10
tag @s remove dl_weapon_w11
tag @s remove dl_weapon_w12
tag @s remove dl_weapon_w13
tag @s remove dl_weapon_w14
tag @s remove dl_weapon_w15
tag @s remove dl_weapon_w16
tag @s remove dl_possessing
tag @s remove dl_zhen_on
scoreboard players set @s dl_zhen_time 0
scoreboard players set @s dl_form_wid 0
execute if score @s dl_pid matches 1 run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_1,distance=..10]
execute if score @s dl_pid matches 2 run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_2,distance=..10]
execute if score @s dl_pid matches 3 run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_3,distance=..10]
execute if score @s dl_pid matches 4 run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_4,distance=..10]
execute if score @s dl_pid matches 5 run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_5,distance=..10]
execute if score @s dl_pid matches 6 run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_6,distance=..10]
execute if score @s dl_pid matches 7 run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_7,distance=..10]
execute if score @s dl_pid matches 8 run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_8,distance=..10]
effect clear @s minecraft:strength
effect clear @s minecraft:speed
effect clear @s minecraft:resistance
effect clear @s minecraft:jump_boost
effect clear @s minecraft:regeneration
effect clear @s minecraft:fire_resistance
playsound minecraft:ui.button.click master @s ~ ~ ~ 0.5 0.8
title @s actionbar {"text":"武魂已收回。","italic":false,"color":"gray"}
tag @s remove dl_wuhun_toggling
