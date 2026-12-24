title @s actionbar {"text":"◆ 天使之翼","color":"red","bold":true}
playsound douluo:skill_holy player @a ~ ~ ~ 1.15 1.0
effect give @s minecraft:slow_falling 20 0 true
effect give @s minecraft:speed 12 2 true
effect give @s minecraft:jump_boost 12 2 true
effect clear @s minecraft:slowness
effect clear @s minecraft:weakness
execute at @s rotated ~ 0 positioned ^ ^ ^7 run tp @s ~ ~ ~
particle minecraft:dust 1.00 0.88 0.48 1.35 ~ ~1.2 ~ 1.8 1.5 1.8 0.08 55
particle minecraft:end_rod ~ ~1 ~ 1.2 1.4 1.2 0.06 28
execute at @s positioned ~1.8 ~0.1 ~0.0 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 16
execute at @s positioned ~0.9 ~0.1 ~1.56 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 16
execute at @s positioned ~-0.9 ~0.1 ~1.56 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 16
execute at @s positioned ~-1.8 ~0.1 ~0.0 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 16
execute at @s positioned ~-0.9 ~0.1 ~-1.56 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 16
execute at @s positioned ~0.9 ~0.1 ~-1.56 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 16
tag @s add dl_caster
execute at @s anchored eyes positioned ^ ^ ^6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] run damage @s 26.0 minecraft:magic by @p[tag=dl_caster]
particle minecraft:end_rod ~ ~1 ~ 0.4 0.4 0.4 0.02 10
tag @s remove dl_caster
