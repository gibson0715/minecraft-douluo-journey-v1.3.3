title @s actionbar {"text":"◆ 亢奋大香肠","color":"gold","bold":true}
playsound douluo:skill_food player @a ~ ~ ~ 1.15 1.0
effect give @a[distance=..16.7] minecraft:strength 12 2 true
effect give @a[distance=..16.7] minecraft:speed 12 2 true
effect give @a[distance=..16.7] minecraft:jump_boost 12 2 true
effect give @a[distance=..16.7] minecraft:absorption 12 2 true
particle minecraft:dust 0.92 0.58 0.32 1.35 ~ ~1.0 ~ 3.0 1.0 3.0 0.08 65
particle minecraft:flame ~ ~1 ~ 2.2 1.0 2.2 0.04 28
particle minecraft:crit ~ ~1 ~ 2.4 1.1 2.4 0.1 20
tag @s add dl_caster
execute at @s anchored eyes positioned ^ ^ ^6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] run damage @s 30.0 minecraft:magic by @p[tag=dl_caster]
particle minecraft:end_rod ~ ~1 ~ 0.4 0.4 0.4 0.02 10
tag @s remove dl_caster
