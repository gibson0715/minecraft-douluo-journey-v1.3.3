execute as @a[tag=dl_possessing] run tag @s remove dl_possessing
execute as @a[tag=dl_zhenshining] run tag @s remove dl_zhenshining
execute as @a[tag=dl_wuhun_on] at @s unless score @s dl_awakened matches 1 run function douluo:gameplay/wuhun/off
execute as @a[tag=dl_wuhun_on,tag=!dl_weapon_on] run effect give @s minecraft:invisibility 60 0 true
execute as @a[tag=dl_wuhun_on,tag=!dl_weapon_on,tag=dl_slot_1] at @s unless entity @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_1,distance=..5] run function douluo:gameplay/wuhun/model_dispatch
execute as @a[tag=dl_wuhun_on,tag=!dl_weapon_on,tag=dl_slot_2] at @s unless entity @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_2,distance=..5] run function douluo:gameplay/wuhun/model_dispatch
execute as @a[tag=dl_wuhun_on,tag=!dl_weapon_on,tag=dl_slot_3] at @s unless entity @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_3,distance=..5] run function douluo:gameplay/wuhun/model_dispatch
execute as @a[tag=dl_wuhun_on,tag=!dl_weapon_on,tag=dl_slot_4] at @s unless entity @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_4,distance=..5] run function douluo:gameplay/wuhun/model_dispatch
execute as @a[tag=dl_wuhun_on,tag=!dl_weapon_on,tag=dl_slot_5] at @s unless entity @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_5,distance=..5] run function douluo:gameplay/wuhun/model_dispatch
execute as @a[tag=dl_wuhun_on,tag=!dl_weapon_on,tag=dl_slot_6] at @s unless entity @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_6,distance=..5] run function douluo:gameplay/wuhun/model_dispatch
execute as @a[tag=dl_wuhun_on,tag=!dl_weapon_on,tag=dl_slot_7] at @s unless entity @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_7,distance=..5] run function douluo:gameplay/wuhun/model_dispatch
execute as @a[tag=dl_wuhun_on,tag=!dl_weapon_on,tag=dl_slot_8] at @s unless entity @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_8,distance=..5] run function douluo:gameplay/wuhun/model_dispatch
