tag @s add dl_caster
title @s actionbar {"text":"◆ 蓝银缠绕","color":"green","bold":true}
playsound douluo:skill_nature player @a ~ ~ ~ 1.15 1.0
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14] at @s run damage @s 30.0 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14] minecraft:slowness 7 4 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14] minecraft:weakness 5 1 true
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14] at @s facing entity @p[tag=dl_caster] feet run tp @s ^ ^ ^0.8
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14] at @s facing entity @p[tag=dl_caster] feet run tp @s ^ ^ ^0.8
execute at @s anchored eyes positioned ^ ^ ^2.8 run particle minecraft:dust 0.22 0.58 0.98 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^5.6 run particle minecraft:dust 0.22 0.58 0.98 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^8.4 run particle minecraft:dust 0.22 0.58 0.98 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^11.2 run particle minecraft:dust 0.22 0.58 0.98 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^14 run particle minecraft:dust 0.22 0.58 0.98 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
particle minecraft:dust 0.22 0.58 0.98 1.35 ~ ~0.5 ~ 3.6 0.8 3.6 0.08 55
particle minecraft:happy_villager ~ ~0.6 ~ 3.4 0.8 3.4 0.05 24
tag @s remove dl_caster
