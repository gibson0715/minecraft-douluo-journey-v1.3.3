title @s actionbar {"text":"◆ 魅惑","color":"aqua","bold":true}
playsound douluo:skill_agile player @a ~ ~ ~ 1.15 1.0
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14.9] minecraft:slowness 7 3 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14.9] minecraft:weakness 7 1 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14.9,tag=!dl_soulbeast] minecraft:glowing 10 0 true
effect give @s minecraft:speed 8 1 true
particle minecraft:dust 1.00 0.76 0.86 1.35 ~ ~1.0 ~ 3.6 0.8 3.6 0.08 65
particle minecraft:heart ~ ~1 ~ 2.6 1.1 2.6 0.04 32
particle minecraft:happy_villager ~ ~1 ~ 2.6 1.1 2.6 0.05 22
tag @s add dl_caster
execute at @s anchored eyes positioned ^ ^ ^6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] run damage @s 26.0 minecraft:magic by @p[tag=dl_caster]
particle minecraft:end_rod ~ ~1 ~ 0.4 0.4 0.4 0.02 10
tag @s remove dl_caster
