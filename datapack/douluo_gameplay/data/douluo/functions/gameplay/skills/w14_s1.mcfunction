title @s actionbar {"text":"◆ 海棠花雨","color":"light_purple","bold":true}
playsound douluo:skill_support player @a ~ ~ ~ 1.15 1.0
effect give @a[distance=..16.7] minecraft:instant_health 1 1 true
effect give @a[distance=..16.7] minecraft:regeneration 7 1 true
particle minecraft:dust 1.00 0.52 0.68 1.35 ~ ~1.0 ~ 3.4 0.9 3.4 0.08 70
particle minecraft:heart ~ ~1 ~ 2.6 1.2 2.6 0.04 32
tag @s add dl_caster
execute at @s anchored eyes positioned ^ ^ ^6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] run damage @s 22.0 minecraft:magic by @p[tag=dl_caster]
particle minecraft:end_rod ~ ~1 ~ 0.4 0.4 0.4 0.02 10
tag @s remove dl_caster
