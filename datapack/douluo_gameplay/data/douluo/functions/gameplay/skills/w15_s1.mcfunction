title @s actionbar {"text":"◆ 恢复大香肠","color":"gold","bold":true}
playsound douluo:skill_food player @a ~ ~ ~ 1.15 1.0
effect give @a[distance=..14.9] minecraft:instant_health 1 1 true
effect give @a[distance=..14.9] minecraft:saturation 1 2 true
particle minecraft:dust 0.92 0.58 0.32 1.35 ~ ~0.9 ~ 2.8 0.8 2.8 0.08 55
particle minecraft:heart ~ ~1 ~ 2 1 2 0.05 24
tag @s add dl_caster
execute at @s anchored eyes positioned ^ ^ ^6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] run damage @s 22.0 minecraft:magic by @p[tag=dl_caster]
particle minecraft:end_rod ~ ~1 ~ 0.4 0.4 0.4 0.02 10
tag @s remove dl_caster
