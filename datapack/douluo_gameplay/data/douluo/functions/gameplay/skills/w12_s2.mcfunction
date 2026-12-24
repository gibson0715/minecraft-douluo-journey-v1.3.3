title @s actionbar {"text":"◆ 魅影迷踪","color":"aqua","bold":true}
playsound douluo:skill_shadow player @a ~ ~ ~ 1.15 1.0
effect give @s minecraft:invisibility 8 0 true
effect give @s minecraft:speed 12 2 true
effect give @s minecraft:slow_falling 10 0 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.6] minecraft:weakness 6 1 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.6] minecraft:blindness 5 1 true
execute at @s rotated ~ 0 positioned ^ ^ ^7 run tp @s ~ ~ ~
particle minecraft:dust 0.40 0.50 0.62 1.35 ~ ~1.0 ~ 1.5 1.2 1.5 0.08 40
particle minecraft:smoke ~ ~1 ~ 1.2 1.0 1.2 0.06 35
tag @s add dl_caster
execute at @s anchored eyes positioned ^ ^ ^6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] run damage @s 26.0 minecraft:magic by @p[tag=dl_caster]
particle minecraft:end_rod ~ ~1 ~ 0.4 0.4 0.4 0.02 10
tag @s remove dl_caster
