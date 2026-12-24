execute at @s run summon minecraft:item_display ~ ~ ~ {Tags:["dl_wuhun_model","dl_wuhun_m15","dl_v15"],item:{id:"minecraft:amethyst_shard",Count:1b,tag:{CustomModelData:1015}},transformation:{translation:[-0.064f,0.812f,0.008f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1.709f,1.709f,1.709f]},view_range:8.0f}
execute at @s if score @s dl_pid matches 1 run tag @e[type=minecraft:item_display,tag=dl_wuhun_model,distance=..3,sort=nearest,limit=1] add dl_wslot_1
execute at @s if score @s dl_pid matches 2 run tag @e[type=minecraft:item_display,tag=dl_wuhun_model,distance=..3,sort=nearest,limit=1] add dl_wslot_2
execute at @s if score @s dl_pid matches 3 run tag @e[type=minecraft:item_display,tag=dl_wuhun_model,distance=..3,sort=nearest,limit=1] add dl_wslot_3
execute at @s if score @s dl_pid matches 4 run tag @e[type=minecraft:item_display,tag=dl_wuhun_model,distance=..3,sort=nearest,limit=1] add dl_wslot_4
execute at @s if score @s dl_pid matches 5 run tag @e[type=minecraft:item_display,tag=dl_wuhun_model,distance=..3,sort=nearest,limit=1] add dl_wslot_5
execute at @s if score @s dl_pid matches 6 run tag @e[type=minecraft:item_display,tag=dl_wuhun_model,distance=..3,sort=nearest,limit=1] add dl_wslot_6
execute at @s if score @s dl_pid matches 7 run tag @e[type=minecraft:item_display,tag=dl_wuhun_model,distance=..3,sort=nearest,limit=1] add dl_wslot_7
execute at @s if score @s dl_pid matches 8 run tag @e[type=minecraft:item_display,tag=dl_wuhun_model,distance=..3,sort=nearest,limit=1] add dl_wslot_8
