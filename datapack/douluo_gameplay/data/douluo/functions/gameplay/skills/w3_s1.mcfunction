tag @s add dl_caster
title @s actionbar {"text":"◆ 凤凰火线","color":"red","bold":true}
playsound douluo:skill_fire player @a ~ ~ ~ 1.15 1.0
execute at @s anchored eyes positioned ^ ^ ^8.8 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..3] run damage @s 21.5 minecraft:on_fire by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^17.5 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..3.3] run damage @s 46 minecraft:on_fire by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..18.5] minecraft:slowness 4 1 true
execute at @s anchored eyes positioned ^ ^ ^2.1 run particle minecraft:dust 1.00 0.38 0.12 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 12
execute at @s anchored eyes positioned ^ ^ ^4.2 run particle minecraft:dust 1.00 0.38 0.12 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 12
execute at @s anchored eyes positioned ^ ^ ^6.3 run particle minecraft:dust 1.00 0.38 0.12 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 12
execute at @s anchored eyes positioned ^ ^ ^8.4 run particle minecraft:dust 1.00 0.38 0.12 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 12
execute at @s anchored eyes positioned ^ ^ ^10.5 run particle minecraft:dust 1.00 0.38 0.12 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 12
execute at @s anchored eyes positioned ^ ^ ^12.6 run particle minecraft:dust 1.00 0.38 0.12 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 12
execute at @s anchored eyes positioned ^ ^ ^14.7 run particle minecraft:dust 1.00 0.38 0.12 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 12
execute at @s anchored eyes positioned ^ ^ ^16.8 run particle minecraft:dust 1.00 0.38 0.12 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 12
execute at @s anchored eyes positioned ^ ^ ^18.9 run particle minecraft:dust 1.00 0.38 0.12 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 12
execute at @s anchored eyes positioned ^ ^ ^21 run particle minecraft:dust 1.00 0.38 0.12 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 12
particle minecraft:flame ~ ~1.0 ~ 2.5 1.2 2.5 0.08 55
tag @s remove dl_caster
