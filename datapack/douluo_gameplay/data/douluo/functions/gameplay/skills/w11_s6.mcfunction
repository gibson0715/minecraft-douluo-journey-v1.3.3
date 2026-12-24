tag @s add dl_caster
title @s actionbar {"text":"◆ 死亡猎杀","color":"green","bold":true}
playsound douluo:skill_poison player @a ~ ~ ~ 1.15 1.0
execute at @s rotated ~ 0 positioned ^ ^ ^9 run tp @s ~ ~ ~
execute at @s anchored eyes positioned ^ ^ ^4.0 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..3.0] run damage @s 67 minecraft:player_attack by @p[tag=dl_caster]
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.0] at @s run damage @s 140.5 minecraft:player_attack by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.0] minecraft:poison 10 3 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.0] minecraft:slowness 8 3 true
particle minecraft:dust 0.58 0.16 0.68 1.35 ~ ~1.12 ~ 3.3 1.5499999999999998 3.3 0.08 59
particle minecraft:item_slime ~ ~1.0 ~ 2.9699999999999998 1.65 2.9699999999999998 0.09 42
execute at @s anchored eyes positioned ^ ^ ^1.7 run particle minecraft:dust 0.58 0.16 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^3.4 run particle minecraft:dust 0.58 0.16 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^5.1 run particle minecraft:dust 0.58 0.16 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^6.8 run particle minecraft:dust 0.58 0.16 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^8.5 run particle minecraft:dust 0.58 0.16 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^10.2 run particle minecraft:dust 0.58 0.16 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^11.9 run particle minecraft:dust 0.58 0.16 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
tag @s remove dl_caster
