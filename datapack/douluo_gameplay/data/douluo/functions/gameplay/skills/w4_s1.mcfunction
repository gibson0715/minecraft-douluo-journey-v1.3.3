tag @s add dl_caster
title @s actionbar {"text":"◆ 白虎烈光波","color":"aqua","bold":true}
playsound douluo:skill_metal player @a ~ ~ ~ 1.15 1.0
execute at @s anchored eyes positioned ^ ^ ^7 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..2.7] run damage @s 20 minecraft:magic by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^15.8 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..3.6] run damage @s 27.5 minecraft:magic by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^24 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] run damage @s 42 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..25.7,tag=!dl_soulbeast] minecraft:glowing 10 0 true
execute at @s anchored eyes positioned ^ ^ ^2.8 run particle minecraft:dust 0.92 0.94 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 9
execute at @s anchored eyes positioned ^ ^ ^5.6 run particle minecraft:dust 0.92 0.94 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 9
execute at @s anchored eyes positioned ^ ^ ^8.4 run particle minecraft:dust 0.92 0.94 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 9
execute at @s anchored eyes positioned ^ ^ ^11.2 run particle minecraft:dust 0.92 0.94 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 9
execute at @s anchored eyes positioned ^ ^ ^14 run particle minecraft:dust 0.92 0.94 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 9
execute at @s anchored eyes positioned ^ ^ ^16.8 run particle minecraft:dust 0.92 0.94 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 9
execute at @s anchored eyes positioned ^ ^ ^19.6 run particle minecraft:dust 0.92 0.94 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 9
execute at @s anchored eyes positioned ^ ^ ^22.4 run particle minecraft:dust 0.92 0.94 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 9
particle minecraft:crit ~ ~1.2 ~ 2.2 1.6 2.2 0.1 55
tag @s remove dl_caster
