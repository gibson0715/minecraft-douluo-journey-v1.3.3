tag @s add dl_caster
title @s actionbar {"text":"◆ 泰坦之锤","color":"red","bold":true}
playsound douluo:skill_metal player @a ~ ~ ~ 1.15 1.0
execute at @s anchored eyes positioned ^ ^ ^5.6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..3.9] run damage @s 46 minecraft:magic by @p[tag=dl_caster]
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..7.3] at @s run damage @s 12.5 minecraft:mob_attack by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..7.3] minecraft:slowness 4 2 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..7.3] minecraft:weakness 4 0 true
particle minecraft:dust 0.95 0.72 0.22 1.35 ~ ~0.8 ~ 2.2 1.4 2.2 0.08 70
particle minecraft:crit ~ ~0.8 ~ 2 0.6 2 0.2 30
particle minecraft:explosion ~ ~0.4 ~ 0.4 0.2 0.4 0 1
tag @s remove dl_caster
