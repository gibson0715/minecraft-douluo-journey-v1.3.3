title @s actionbar {"text":"◆ 白虎护身障","color":"aqua","bold":true}
playsound douluo:skill_metal player @a ~ ~ ~ 1.15 1.0
effect give @s minecraft:absorption 14 3 true
effect give @s minecraft:resistance 14 2 true
effect give @s minecraft:health_boost 10 1 true
effect clear @s minecraft:slowness
effect clear @s minecraft:weakness
particle minecraft:dust 0.92 0.94 1.00 1.35 ~ ~1.1 ~ 1.8 1.5 1.8 0.08 60
particle minecraft:end_rod ~ ~1 ~ 0.9 1.1 0.9 0.05 22
execute at @s positioned ~1.9 ~0.2 ~0.0 run particle minecraft:dust 0.92 0.94 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 20
execute at @s positioned ~0.0 ~0.2 ~1.9 run particle minecraft:dust 0.92 0.94 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 20
execute at @s positioned ~-1.9 ~0.2 ~0.0 run particle minecraft:dust 0.92 0.94 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 20
execute at @s positioned ~-0.0 ~0.2 ~-1.9 run particle minecraft:dust 0.92 0.94 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 20
tag @s add dl_caster
execute at @s anchored eyes positioned ^ ^ ^6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] run damage @s 26.0 minecraft:magic by @p[tag=dl_caster]
particle minecraft:end_rod ~ ~1 ~ 0.4 0.4 0.4 0.02 10
tag @s remove dl_caster
