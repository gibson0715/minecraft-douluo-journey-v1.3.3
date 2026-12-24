tag @s add dl_caster
title @s actionbar {"text":"◆ 寒英之聚","color":"red","bold":true}
playsound douluo:skill_holy player @a ~ ~ ~ 1.15 1.0
execute at @s anchored eyes positioned ^ ^ ^5.0 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..3.0] run damage @s 50 minecraft:player_attack by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^10.0 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..3.4] run damage @s 112 minecraft:player_attack by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..10.0] minecraft:slowness 7 3 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..10.0] minecraft:weakness 7 2 true
effect give @s minecraft:strength 14 2 true
particle minecraft:dust 1.00 0.80 0.28 1.35 ~ ~1.0 ~ 2.85 1.4 2.85 0.08 50
particle minecraft:end_rod ~ ~1.0 ~ 2.565 1.425 2.565 0.09 34
tag @s remove dl_caster
