tag @s add dl_caster
title @s actionbar {"text":"◆ 雷龙灭世","color":"red","bold":true}
playsound douluo:skill_lightning player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.55 1.2
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..10.0] at @s run damage @s 212 minecraft:player_attack by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^8.0 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.5] run damage @s 94 minecraft:player_attack by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..10.0] minecraft:slowness 10 4 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..10.0] minecraft:weakness 10 4 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..10.0] minecraft:glowing 12 0 true
effect give @s minecraft:resistance 18 3 true
effect give @s minecraft:speed 18 3 true
particle minecraft:dust 0.35 0.62 1.00 1.35 ~ ~1.48 ~ 4.65 2.0 4.65 0.08 86
particle minecraft:electric_spark ~ ~1.0 ~ 4.1850000000000005 2.325 4.1850000000000005 0.09 66
execute at @s positioned ~5.45 ~0.3 ~0.0 run particle minecraft:dust 0.35 0.62 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~3.85 ~0.3 ~3.85 run particle minecraft:dust 0.35 0.62 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~0.0 ~0.3 ~5.45 run particle minecraft:dust 0.35 0.62 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-3.85 ~0.3 ~3.85 run particle minecraft:dust 0.35 0.62 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-5.45 ~0.3 ~0.0 run particle minecraft:dust 0.35 0.62 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-3.85 ~0.3 ~-3.85 run particle minecraft:dust 0.35 0.62 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-0.0 ~0.3 ~-5.45 run particle minecraft:dust 0.35 0.62 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~3.85 ~0.3 ~-3.85 run particle minecraft:dust 0.35 0.62 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s anchored eyes positioned ^ ^ ^1.7 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^3.4 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^5.1 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^6.8 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^8.5 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^10.2 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^11.9 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^13.6 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
tag @s remove dl_caster
