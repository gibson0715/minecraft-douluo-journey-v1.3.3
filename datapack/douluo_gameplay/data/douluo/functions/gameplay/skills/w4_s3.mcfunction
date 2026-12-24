title @s actionbar {"text":"◆ 白虎金刚变","color":"aqua","bold":true}
playsound douluo:skill_metal player @a ~ ~ ~ 1.15 1.0
effect give @s minecraft:strength 14 2 true
effect give @s minecraft:speed 14 1 true
effect give @s minecraft:resistance 14 1 true
effect give @s minecraft:health_boost 12 2 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..12.2] minecraft:weakness 8 1 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..12.2] minecraft:slowness 6 1 true
particle minecraft:dust 0.92 0.94 1.00 1.35 ~ ~1.2 ~ 3.6 1.5 3.6 0.08 85
execute at @s positioned ~4.4 ~0.3 ~0.0 run particle minecraft:dust 0.92 0.94 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~3.11 ~0.3 ~3.11 run particle minecraft:dust 0.92 0.94 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~0.0 ~0.3 ~4.4 run particle minecraft:dust 0.92 0.94 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-3.11 ~0.3 ~3.11 run particle minecraft:dust 0.92 0.94 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-4.4 ~0.3 ~0.0 run particle minecraft:dust 0.92 0.94 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-3.11 ~0.3 ~-3.11 run particle minecraft:dust 0.92 0.94 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-0.0 ~0.3 ~-4.4 run particle minecraft:dust 0.92 0.94 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~3.11 ~0.3 ~-3.11 run particle minecraft:dust 0.92 0.94 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
particle minecraft:crit ~ ~1.0 ~ 4.0 1.2 4.0 0.12 40
tag @s add dl_caster
execute at @s anchored eyes positioned ^ ^ ^6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] run damage @s 30.0 minecraft:magic by @p[tag=dl_caster]
particle minecraft:end_rod ~ ~1 ~ 0.4 0.4 0.4 0.02 10
tag @s remove dl_caster
