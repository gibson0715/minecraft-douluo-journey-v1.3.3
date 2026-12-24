tag @s add dl_caster
title @s actionbar {"text":"◆ 七杀剑意","color":"red","bold":true}
playsound douluo:skill_metal player @a ~ ~ ~ 1.15 1.0
effect give @s minecraft:speed 12 2 true
effect give @s minecraft:strength 12 2 true
effect give @s minecraft:absorption 12 2 true
execute at @s anchored eyes positioned ^ ^ ^12.2 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..2.7] run damage @s 33.5 minecraft:magic by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^22.8 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..3.8] run damage @s 74 minecraft:player_attack by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..23.9,tag=!dl_soulbeast] minecraft:glowing 10 0 true
execute at @s anchored eyes positioned ^ ^ ^2.1 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^4.2 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^6.3 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^8.4 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^10.5 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^12.6 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^14.7 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^16.8 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^18.9 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^21 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^23.1 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
particle minecraft:dust 0.78 0.88 1.00 1.35 ~ ~1.2 ~ 1.4 2.0 1.4 0.08 55
particle minecraft:end_rod ~ ~1 ~ 1 1.6 1 0.05 24
tag @s remove dl_caster
