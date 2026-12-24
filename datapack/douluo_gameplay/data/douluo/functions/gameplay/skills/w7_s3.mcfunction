tag @s add dl_caster
title @s actionbar {"text":"◆ 蓝银霸王枪","color":"green","bold":true}
playsound douluo:skill_nature player @a ~ ~ ~ 1.15 1.0
execute at @s anchored eyes positioned ^ ^ ^8.8 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..2.4] run damage @s 27.5 minecraft:player_attack by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^19.2 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..3.6] run damage @s 56 minecraft:player_attack by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..20.3] minecraft:weakness 6 1 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..20.3] minecraft:slowness 5 2 true
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..20.3] at @s facing entity @p[tag=dl_caster] feet run tp @s ^ ^ ^0.9
execute at @s anchored eyes positioned ^ ^ ^1.8 run particle minecraft:dust 0.22 0.58 0.98 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 12
execute at @s anchored eyes positioned ^ ^ ^3.5 run particle minecraft:dust 0.22 0.58 0.98 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 12
execute at @s anchored eyes positioned ^ ^ ^5.2 run particle minecraft:dust 0.22 0.58 0.98 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 12
execute at @s anchored eyes positioned ^ ^ ^7 run particle minecraft:dust 0.22 0.58 0.98 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 12
execute at @s anchored eyes positioned ^ ^ ^8.8 run particle minecraft:dust 0.22 0.58 0.98 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 12
execute at @s anchored eyes positioned ^ ^ ^10.5 run particle minecraft:dust 0.22 0.58 0.98 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 12
execute at @s anchored eyes positioned ^ ^ ^12.2 run particle minecraft:dust 0.22 0.58 0.98 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 12
execute at @s anchored eyes positioned ^ ^ ^14 run particle minecraft:dust 0.22 0.58 0.98 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 12
execute at @s anchored eyes positioned ^ ^ ^15.8 run particle minecraft:dust 0.22 0.58 0.98 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 12
execute at @s anchored eyes positioned ^ ^ ^17.5 run particle minecraft:dust 0.22 0.58 0.98 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 12
execute at @s anchored eyes positioned ^ ^ ^19.2 run particle minecraft:dust 0.22 0.58 0.98 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 12
execute at @s anchored eyes positioned ^ ^ ^21 run particle minecraft:dust 0.22 0.58 0.98 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 12
particle minecraft:dust 0.22 0.58 0.98 1.35 ~ ~1.2 ~ 1.5 1.2 1.5 0.08 45
tag @s remove dl_caster
