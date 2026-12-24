tag @s add dl_caster
title @s actionbar {"text":"◆ 万剑归宗","color":"red","bold":true}
playsound douluo:skill_metal player @a ~ ~ ~ 1.15 1.0
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..11.0] at @s run damage @s 44 minecraft:player_attack by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^8.0 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..5.0] run damage @s 132 minecraft:player_attack by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^14.0 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.0] run damage @s 35 minecraft:player_attack by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..11.0] minecraft:slowness 8 3 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..11.0] minecraft:weakness 8 3 true
particle minecraft:dust 0.78 0.88 1.00 1.35 ~ ~1.12 ~ 3.3 1.5499999999999998 3.3 0.08 59
particle minecraft:crit ~ ~1.0 ~ 2.9699999999999998 1.65 2.9699999999999998 0.09 42
execute at @s anchored eyes positioned ^ ^ ^1.7 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^3.4 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^5.1 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^6.8 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^8.5 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^10.2 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^11.9 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
tag @s remove dl_caster
