title @s actionbar {"text":"◆ 通天护体","color":"red","bold":true}
playsound douluo:skill_holy player @a ~ ~ ~ 1.15 1.0
effect give @s minecraft:absorption 13 3 true
effect give @s minecraft:resistance 13 2 true
effect give @s minecraft:regeneration 8 1 true
effect clear @s minecraft:poison
effect clear @s minecraft:wither
particle minecraft:dust 1.00 0.80 0.28 1.35 ~ ~1.0 ~ 1.8 1.2 1.8 0.08 50
particle minecraft:heart ~ ~1 ~ 1 1 1 0.05 12
particle minecraft:end_rod ~ ~1 ~ 1.2 1.2 1.2 0.06 20
tag @s add dl_caster
execute at @s anchored eyes positioned ^ ^ ^6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] run damage @s 26.0 minecraft:magic by @p[tag=dl_caster]
particle minecraft:end_rod ~ ~1 ~ 0.4 0.4 0.4 0.02 10
tag @s remove dl_caster
