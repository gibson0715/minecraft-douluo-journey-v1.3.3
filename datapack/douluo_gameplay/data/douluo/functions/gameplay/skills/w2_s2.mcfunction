tag @s add dl_caster
title @s actionbar {"text":"◆ 雷霆万钧","color":"red","bold":true}
playsound douluo:skill_lightning player @a ~ ~ ~ 1.15 1.0
execute at @s anchored eyes positioned ^ ^ ^8.8 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..3.3] run damage @s 24.5 minecraft:magic by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^17.5 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.5] run damage @s 60 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..18.5] minecraft:slowness 5 2 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..18.5,tag=!dl_soulbeast] minecraft:glowing 8 0 true
execute at @s anchored eyes positioned ^ ^ ^2.4 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^4.9 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^7.4 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^9.8 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^12.2 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^14.7 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^17.2 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^19.6 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
particle minecraft:electric_spark ~ ~1.2 ~ 4.5 1.4 4.5 0.2 70
tag @s remove dl_caster
