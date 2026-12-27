# V1.4.1 1A：收回武魂即退出战斗状态；幂等、可被死亡/睡觉/弹窗/失焦/自愈重复调用，无残留则静默清理。
tag @s add dl_wuhun_was_on
scoreboard players set @s dl_combat 0
tag @s remove dl_wuhun_on
tag @s remove dl_weapon_on
tag @s remove dl_possessing
tag @s remove dl_zhen_on
tag @s remove dl_wuhun_toggling
tag @s remove dl_zhen_done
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
execute if entity @s[tag=dl_wuhun_was_on] run playsound minecraft:ui.button.click master @s ~ ~ ~ 0.5 0.8
execute if entity @s[tag=dl_wuhun_was_on] run title @s actionbar {"text":"武魂已收回。","italic":false,"color":"gray"}
tag @s remove dl_wuhun_was_on
scoreboard players set @s dl_zhen_time 0
scoreboard players set @s dl_form_wid 0
execute if score @s dl_pid matches 1 run execute in minecraft:overworld run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_1]
execute if score @s dl_pid matches 1 run execute in minecraft:the_nether run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_1]
execute if score @s dl_pid matches 1 run execute in minecraft:the_end run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_1]
execute if score @s dl_pid matches 1 run execute in douluo:slaughter_city run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_1]
execute if score @s dl_pid matches 1 run execute in douluo:boss_arena run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_1]
execute if score @s dl_pid matches 1 run execute in douluo:god_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_1]
execute if score @s dl_pid matches 1 run execute in douluo:scarlet_altar run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_1]
execute if score @s dl_pid matches 1 run execute in douluo:seagod_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_1]
execute if score @s dl_pid matches 1 run execute in douluo:tangmen_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_1]
execute if score @s dl_pid matches 2 run execute in minecraft:overworld run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_2]
execute if score @s dl_pid matches 2 run execute in minecraft:the_nether run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_2]
execute if score @s dl_pid matches 2 run execute in minecraft:the_end run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_2]
execute if score @s dl_pid matches 2 run execute in douluo:slaughter_city run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_2]
execute if score @s dl_pid matches 2 run execute in douluo:boss_arena run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_2]
execute if score @s dl_pid matches 2 run execute in douluo:god_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_2]
execute if score @s dl_pid matches 2 run execute in douluo:scarlet_altar run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_2]
execute if score @s dl_pid matches 2 run execute in douluo:seagod_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_2]
execute if score @s dl_pid matches 2 run execute in douluo:tangmen_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_2]
execute if score @s dl_pid matches 3 run execute in minecraft:overworld run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_3]
execute if score @s dl_pid matches 3 run execute in minecraft:the_nether run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_3]
execute if score @s dl_pid matches 3 run execute in minecraft:the_end run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_3]
execute if score @s dl_pid matches 3 run execute in douluo:slaughter_city run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_3]
execute if score @s dl_pid matches 3 run execute in douluo:boss_arena run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_3]
execute if score @s dl_pid matches 3 run execute in douluo:god_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_3]
execute if score @s dl_pid matches 3 run execute in douluo:scarlet_altar run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_3]
execute if score @s dl_pid matches 3 run execute in douluo:seagod_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_3]
execute if score @s dl_pid matches 3 run execute in douluo:tangmen_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_3]
execute if score @s dl_pid matches 4 run execute in minecraft:overworld run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_4]
execute if score @s dl_pid matches 4 run execute in minecraft:the_nether run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_4]
execute if score @s dl_pid matches 4 run execute in minecraft:the_end run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_4]
execute if score @s dl_pid matches 4 run execute in douluo:slaughter_city run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_4]
execute if score @s dl_pid matches 4 run execute in douluo:boss_arena run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_4]
execute if score @s dl_pid matches 4 run execute in douluo:god_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_4]
execute if score @s dl_pid matches 4 run execute in douluo:scarlet_altar run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_4]
execute if score @s dl_pid matches 4 run execute in douluo:seagod_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_4]
execute if score @s dl_pid matches 4 run execute in douluo:tangmen_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_4]
execute if score @s dl_pid matches 5 run execute in minecraft:overworld run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_5]
execute if score @s dl_pid matches 5 run execute in minecraft:the_nether run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_5]
execute if score @s dl_pid matches 5 run execute in minecraft:the_end run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_5]
execute if score @s dl_pid matches 5 run execute in douluo:slaughter_city run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_5]
execute if score @s dl_pid matches 5 run execute in douluo:boss_arena run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_5]
execute if score @s dl_pid matches 5 run execute in douluo:god_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_5]
execute if score @s dl_pid matches 5 run execute in douluo:scarlet_altar run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_5]
execute if score @s dl_pid matches 5 run execute in douluo:seagod_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_5]
execute if score @s dl_pid matches 5 run execute in douluo:tangmen_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_5]
execute if score @s dl_pid matches 6 run execute in minecraft:overworld run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_6]
execute if score @s dl_pid matches 6 run execute in minecraft:the_nether run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_6]
execute if score @s dl_pid matches 6 run execute in minecraft:the_end run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_6]
execute if score @s dl_pid matches 6 run execute in douluo:slaughter_city run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_6]
execute if score @s dl_pid matches 6 run execute in douluo:boss_arena run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_6]
execute if score @s dl_pid matches 6 run execute in douluo:god_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_6]
execute if score @s dl_pid matches 6 run execute in douluo:scarlet_altar run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_6]
execute if score @s dl_pid matches 6 run execute in douluo:seagod_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_6]
execute if score @s dl_pid matches 6 run execute in douluo:tangmen_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_6]
execute if score @s dl_pid matches 7 run execute in minecraft:overworld run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_7]
execute if score @s dl_pid matches 7 run execute in minecraft:the_nether run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_7]
execute if score @s dl_pid matches 7 run execute in minecraft:the_end run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_7]
execute if score @s dl_pid matches 7 run execute in douluo:slaughter_city run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_7]
execute if score @s dl_pid matches 7 run execute in douluo:boss_arena run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_7]
execute if score @s dl_pid matches 7 run execute in douluo:god_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_7]
execute if score @s dl_pid matches 7 run execute in douluo:scarlet_altar run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_7]
execute if score @s dl_pid matches 7 run execute in douluo:seagod_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_7]
execute if score @s dl_pid matches 7 run execute in douluo:tangmen_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_7]
execute if score @s dl_pid matches 8 run execute in minecraft:overworld run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_8]
execute if score @s dl_pid matches 8 run execute in minecraft:the_nether run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_8]
execute if score @s dl_pid matches 8 run execute in minecraft:the_end run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_8]
execute if score @s dl_pid matches 8 run execute in douluo:slaughter_city run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_8]
execute if score @s dl_pid matches 8 run execute in douluo:boss_arena run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_8]
execute if score @s dl_pid matches 8 run execute in douluo:god_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_8]
execute if score @s dl_pid matches 8 run execute in douluo:scarlet_altar run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_8]
execute if score @s dl_pid matches 8 run execute in douluo:seagod_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_8]
execute if score @s dl_pid matches 8 run execute in douluo:tangmen_realm run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_8]
execute in minecraft:overworld run kill @e[type=minecraft:item_display,tag=dl_zhen_model]
execute in minecraft:the_nether run kill @e[type=minecraft:item_display,tag=dl_zhen_model]
execute in minecraft:the_end run kill @e[type=minecraft:item_display,tag=dl_zhen_model]
execute in douluo:slaughter_city run kill @e[type=minecraft:item_display,tag=dl_zhen_model]
execute in douluo:boss_arena run kill @e[type=minecraft:item_display,tag=dl_zhen_model]
execute in douluo:god_realm run kill @e[type=minecraft:item_display,tag=dl_zhen_model]
execute in douluo:scarlet_altar run kill @e[type=minecraft:item_display,tag=dl_zhen_model]
execute in douluo:seagod_realm run kill @e[type=minecraft:item_display,tag=dl_zhen_model]
execute in douluo:tangmen_realm run kill @e[type=minecraft:item_display,tag=dl_zhen_model]
