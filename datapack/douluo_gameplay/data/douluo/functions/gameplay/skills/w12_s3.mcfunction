tag @s add dl_caster
title @s actionbar {"text":"◆ 怨灵冲击","color":"aqua","bold":true}
playsound douluo:skill_shadow player @a ~ ~ ~ 1.15 1.0
execute at @s anchored eyes positioned ^ ^ ^7 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..3.3] run damage @s 28 minecraft:magic by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^15.8 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] run damage @s 70 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..16.7] minecraft:blindness 6 1 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..16.7] minecraft:wither 5 1 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..16.7] minecraft:levitation 5 1 true
execute at @s anchored eyes positioned ^ ^ ^2.4 run particle minecraft:dust 0.40 0.50 0.62 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^4.9 run particle minecraft:dust 0.40 0.50 0.62 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^7.4 run particle minecraft:dust 0.40 0.50 0.62 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^9.8 run particle minecraft:dust 0.40 0.50 0.62 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^12.2 run particle minecraft:dust 0.40 0.50 0.62 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^14.7 run particle minecraft:dust 0.40 0.50 0.62 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^17.2 run particle minecraft:dust 0.40 0.50 0.62 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
particle minecraft:dust 0.40 0.50 0.62 1.35 ~ ~1.0 ~ 2.8 1.4 2.8 0.08 60
particle minecraft:soul_fire_flame ~ ~1 ~ 2.4 1.0 2.4 0.06 35
tag @s remove dl_caster
