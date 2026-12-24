tag @s add dl_caster
title @s actionbar {"text":"◆ 蓝银囚笼","color":"green","bold":true}
playsound douluo:skill_nature player @a ~ ~ ~ 1.15 1.0
execute at @s anchored eyes positioned ^ ^ ^8.8 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..5.7] run damage @s 44.5 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..16.3] minecraft:slowness 9 6 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..16.3] minecraft:weakness 7 1 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..16.3] minecraft:poison 7 1 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..16.3,tag=!dl_soulbeast] minecraft:glowing 9 0 true
execute at @s rotated ~ 0 positioned ^ ^ ^8.8 run particle minecraft:dust 0.22 0.58 0.98 1.5 ~ ~0.2 ~ 2.2 0.02 2.2 0.02 40
execute at @s rotated ~ 0 positioned ^ ^ ^8.8 run particle minecraft:dust 0.22 0.58 0.98 1.5 ~ ~0.9 ~ 2.2 0.02 2.2 0.02 40
execute at @s rotated ~ 0 positioned ^ ^ ^8.8 run particle minecraft:dust 0.22 0.58 0.98 1.5 ~ ~1.6 ~ 2.2 0.02 2.2 0.02 40
execute at @s rotated ~ 0 positioned ^ ^ ^8.8 run particle minecraft:dust 0.22 0.58 0.98 1.5 ~ ~2.3 ~ 2.2 0.02 2.2 0.02 40
particle minecraft:dust 0.22 0.58 0.98 1.35 ~ ~1.0 ~ 3.0 1.5 3.0 0.08 60
tag @s remove dl_caster
