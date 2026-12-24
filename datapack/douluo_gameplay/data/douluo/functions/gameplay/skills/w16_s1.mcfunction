tag @s add dl_caster
title @s actionbar {"text":"◆ 腰弓","color":"aqua","bold":true}
playsound douluo:skill_agile player @a ~ ~ ~ 1.15 1.0
tp @s ^ ^1.2 ^-3.0
execute at @s anchored eyes positioned ^ ^ ^6.6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.8] run damage @s 42 minecraft:magic by @p[tag=dl_caster]
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.4] at @s run damage @s 12 minecraft:player_attack by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.4] minecraft:slowness 5 1 true
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.4] at @s run tp @s ~ ~1 ~
particle minecraft:dust 1.00 0.76 0.86 1.35 ~ ~0.8 ~ 2.0 1.2 2.0 0.08 45
particle minecraft:cloud ~ ~0.3 ~ 1.8 0.2 1.8 0.04 24
particle minecraft:sweep_attack ~ ~1.2 ~ 2 0.8 2 0 3
tag @s remove dl_caster
