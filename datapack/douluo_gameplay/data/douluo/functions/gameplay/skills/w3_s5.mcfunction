tag @s add dl_caster
title @s actionbar {"text":"◆ 凤凰流星雨","color":"red","bold":true}
playsound douluo:skill_fire player @a ~ ~ ~ 1.15 1.0
execute at @s anchored eyes positioned ^ ^ ^4.0 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..3.0] run damage @s 32.5 minecraft:on_fire by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^7.0 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..3.2] run damage @s 36 minecraft:on_fire by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^10.0 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..3.4] run damage @s 112 minecraft:on_fire by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..10.0] minecraft:slowness 7 2 true
particle minecraft:dust 1.00 0.38 0.12 1.35 ~ ~1.0 ~ 2.85 1.4 2.85 0.08 50
particle minecraft:flame ~ ~1.0 ~ 2.565 1.425 2.565 0.09 34
tag @s remove dl_caster
