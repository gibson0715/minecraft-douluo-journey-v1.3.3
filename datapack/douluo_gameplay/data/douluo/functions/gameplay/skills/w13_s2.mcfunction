title @s actionbar {"text":"◆ 速度增幅","color":"light_purple","bold":true}
playsound douluo:skill_support player @a ~ ~ ~ 1.15 1.0
effect give @a[distance=..18.5] minecraft:speed 14 3 true
effect give @a[distance=..18.5] minecraft:jump_boost 14 2 true
particle minecraft:dust 0.95 0.76 1.00 1.35 ~ ~0.8 ~ 3.4 0.8 3.4 0.08 65
particle minecraft:cloud ~ ~0.4 ~ 2.4 0.3 2.4 0.04 20
particle minecraft:end_rod ~ ~0.6 ~ 2.2 0.5 2.2 0.1 24
tag @s add dl_caster
execute at @s anchored eyes positioned ^ ^ ^6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] run damage @s 26.0 minecraft:magic by @p[tag=dl_caster]
particle minecraft:end_rod ~ ~1 ~ 0.4 0.4 0.4 0.02 10
tag @s remove dl_caster
