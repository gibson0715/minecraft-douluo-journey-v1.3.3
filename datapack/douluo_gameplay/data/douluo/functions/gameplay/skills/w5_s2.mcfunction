tag @s add dl_caster
title @s actionbar {"text":"◆ 剑气纵横","color":"red","bold":true}
playsound douluo:skill_metal player @a ~ ~ ~ 1.15 1.0
execute at @s anchored eyes positioned ^ ^ ^10.5 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..3.9] run damage @s 25.5 minecraft:magic by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^17.5 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.5] run damage @s 60 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..18.5] minecraft:slowness 5 1 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..18.5] minecraft:wither 5 1 true
execute at @s rotated ~-16 ~ anchored eyes positioned ^ ^ ^4.4 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.18 0.18 0.18 0.02 7
execute at @s rotated ~-16 ~ anchored eyes positioned ^ ^ ^8.8 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.18 0.18 0.18 0.02 7
execute at @s rotated ~-16 ~ anchored eyes positioned ^ ^ ^13.1 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.18 0.18 0.18 0.02 7
execute at @s rotated ~-16 ~ anchored eyes positioned ^ ^ ^17.5 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.18 0.18 0.18 0.02 7
execute at @s rotated ~0 ~ anchored eyes positioned ^ ^ ^4.4 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.18 0.18 0.18 0.02 7
execute at @s rotated ~0 ~ anchored eyes positioned ^ ^ ^8.8 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.18 0.18 0.18 0.02 7
execute at @s rotated ~0 ~ anchored eyes positioned ^ ^ ^13.1 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.18 0.18 0.18 0.02 7
execute at @s rotated ~0 ~ anchored eyes positioned ^ ^ ^17.5 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.18 0.18 0.18 0.02 7
execute at @s rotated ~16 ~ anchored eyes positioned ^ ^ ^4.4 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.18 0.18 0.18 0.02 7
execute at @s rotated ~16 ~ anchored eyes positioned ^ ^ ^8.8 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.18 0.18 0.18 0.02 7
execute at @s rotated ~16 ~ anchored eyes positioned ^ ^ ^13.1 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.18 0.18 0.18 0.02 7
execute at @s rotated ~16 ~ anchored eyes positioned ^ ^ ^17.5 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.18 0.18 0.18 0.02 7
particle minecraft:sweep_attack ~ ~1 ~ 4 1 4 0 6
tag @s remove dl_caster
