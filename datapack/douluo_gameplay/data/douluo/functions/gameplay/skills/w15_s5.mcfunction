title @s actionbar {"text":"◆ 急速飞行蘑菇肠","color":"gold","bold":true}
playsound douluo:skill_food player @a ~ ~ ~ 1.15 1.0
effect give @a[distance=..16] minecraft:slow_falling 20 0 true
effect give @a[distance=..16] minecraft:speed 18 3 true
effect give @a[distance=..16] minecraft:jump_boost 18 3 true
particle minecraft:dust 0.92 0.58 0.32 1.35 ~ ~1.0 ~ 2.85 1.4 2.85 0.08 50
particle minecraft:heart ~ ~1.0 ~ 2.565 1.425 2.565 0.09 34
tag @s add dl_caster
execute at @s anchored eyes positioned ^ ^ ^6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] run damage @s 38.0 minecraft:magic by @p[tag=dl_caster]
particle minecraft:end_rod ~ ~1 ~ 0.4 0.4 0.4 0.02 10
tag @s remove dl_caster
