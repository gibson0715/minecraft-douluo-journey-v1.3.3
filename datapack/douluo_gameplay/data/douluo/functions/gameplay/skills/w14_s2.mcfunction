title @s actionbar {"text":"◆ 九心回春","color":"light_purple","bold":true}
playsound douluo:skill_support player @a ~ ~ ~ 1.15 1.0
effect give @a[distance=..14.9] minecraft:instant_health 1 3 true
effect give @a[distance=..14.9] minecraft:health_boost 10 2 true
effect give @a[distance=..14.9] minecraft:regeneration 8 2 true
particle minecraft:dust 1.00 0.52 0.68 1.35 ~ ~0.9 ~ 2.6 1.0 2.6 0.08 60
particle minecraft:heart ~ ~1 ~ 2 1 2 0.05 28
particle minecraft:happy_villager ~ ~1 ~ 2 1 2 0.05 20
tag @s add dl_caster
execute at @s anchored eyes positioned ^ ^ ^6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] run damage @s 26.0 minecraft:magic by @p[tag=dl_caster]
particle minecraft:end_rod ~ ~1 ~ 0.4 0.4 0.4 0.02 10
tag @s remove dl_caster
