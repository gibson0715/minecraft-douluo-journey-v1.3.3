# V1.4.1 双模式：开启武魂即进入战斗状态（dl_combat=1，客户端 HUD / 物品交互开关依据）
scoreboard players set @s dl_combat 1
execute if score @s dl_wuhun matches 1 run function douluo:gameplay/wuhun/on_weapon_1
execute if score @s dl_wuhun matches 5 run function douluo:gameplay/wuhun/on_weapon_5
execute if score @s dl_wuhun matches 2 run function douluo:gameplay/wuhun/on_form_2
execute if score @s dl_wuhun matches 3 run function douluo:gameplay/wuhun/on_form_3
execute if score @s dl_wuhun matches 4 run function douluo:gameplay/wuhun/on_form_4
execute if score @s dl_wuhun matches 6 run function douluo:gameplay/wuhun/on_form_6
execute if score @s dl_wuhun matches 7 run function douluo:gameplay/wuhun/on_form_7
execute if score @s dl_wuhun matches 8 run function douluo:gameplay/wuhun/on_form_8
execute if score @s dl_wuhun matches 9 run function douluo:gameplay/wuhun/on_form_9
execute if score @s dl_wuhun matches 10 run function douluo:gameplay/wuhun/on_form_10
execute if score @s dl_wuhun matches 11 run function douluo:gameplay/wuhun/on_form_11
execute if score @s dl_wuhun matches 12 run function douluo:gameplay/wuhun/on_form_12
execute if score @s dl_wuhun matches 13 run function douluo:gameplay/wuhun/on_form_13
execute if score @s dl_wuhun matches 14 run function douluo:gameplay/wuhun/on_form_14
execute if score @s dl_wuhun matches 15 run function douluo:gameplay/wuhun/on_form_15
execute if score @s dl_wuhun matches 16 run function douluo:gameplay/wuhun/on_form_16
