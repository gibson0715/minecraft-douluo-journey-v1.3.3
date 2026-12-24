tag @s add dl_caster
title @s actionbar {"text":"◆ 蛛丝束缚","color":"green","bold":true}
playsound douluo:skill_poison player @a ~ ~ ~ 1.15 1.0
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14] at @s run damage @s 30.0 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14] minecraft:slowness 8 5 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14] minecraft:poison 5 1 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14] minecraft:weakness 5 1 true
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14] at @s facing entity @p[tag=dl_caster] feet run tp @s ^ ^ ^0.9
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14] at @s facing entity @p[tag=dl_caster] feet run tp @s ^ ^ ^0.9
execute at @s anchored eyes positioned ^ ^ ^2.4 run particle minecraft:dust 0.58 0.16 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
execute at @s anchored eyes positioned ^ ^ ^4.9 run particle minecraft:dust 0.58 0.16 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
execute at @s anchored eyes positioned ^ ^ ^7.4 run particle minecraft:dust 0.58 0.16 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
execute at @s anchored eyes positioned ^ ^ ^9.8 run particle minecraft:dust 0.58 0.16 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
execute at @s anchored eyes positioned ^ ^ ^12.2 run particle minecraft:dust 0.58 0.16 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
particle minecraft:dust 0.58 0.16 0.68 1.35 ~ ~0.5 ~ 3.4 0.8 3.4 0.08 55
particle minecraft:item_slime ~ ~0.8 ~ 2.6 0.5 2.6 0.03 20
tag @s remove dl_caster
