title @s actionbar {"text":"◆ 昊天护体","color":"red","bold":true}
playsound douluo:skill_metal player @a ~ ~ ~ 1.15 1.0
effect give @s minecraft:resistance 14 2 true
effect give @s minecraft:absorption 14 3 true
effect give @s minecraft:slowness 4 0 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.6] minecraft:slowness 5 1 true
particle minecraft:dust 0.95 0.72 0.22 1.35 ~ ~1.0 ~ 1.5 1.4 1.5 0.08 55
particle minecraft:end_rod ~ ~1 ~ 0.7 1.1 0.7 0.04 18
execute at @s positioned ~1.7 ~0.2 ~0.0 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 18
execute at @s positioned ~0.0 ~0.2 ~1.7 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 18
execute at @s positioned ~-1.7 ~0.2 ~0.0 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 18
execute at @s positioned ~-0.0 ~0.2 ~-1.7 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 18
tag @s add dl_caster
execute at @s anchored eyes positioned ^ ^ ^6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] run damage @s 26.0 minecraft:magic by @p[tag=dl_caster]
particle minecraft:end_rod ~ ~1 ~ 0.4 0.4 0.4 0.02 10
tag @s remove dl_caster
