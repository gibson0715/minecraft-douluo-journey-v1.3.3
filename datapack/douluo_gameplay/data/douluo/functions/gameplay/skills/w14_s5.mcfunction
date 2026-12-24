title @s actionbar {"text":"◆ 海棠守护","color":"light_purple","bold":true}
playsound douluo:skill_support player @a ~ ~ ~ 1.15 1.0
effect clear @a[distance=..16] minecraft:poison
effect clear @a[distance=..16] minecraft:wither
effect clear @a[distance=..16] minecraft:slowness
effect clear @a[distance=..16] minecraft:weakness
effect clear @a[distance=..16] minecraft:blindness
effect clear @a[distance=..16] minecraft:nausea
effect clear @a[distance=..16] minecraft:hunger
effect clear @a[distance=..16] minecraft:levitation
effect clear @a[distance=..16] minecraft:mining_fatigue
effect give @a[distance=..16] minecraft:absorption 14 4 true
effect give @a[distance=..16] minecraft:resistance 14 2 true
effect give @a[distance=..16] minecraft:regeneration 14 2 true
particle minecraft:dust 1.00 0.52 0.68 1.35 ~ ~1.0 ~ 2.85 1.4 2.85 0.08 50
particle minecraft:totem_of_undying ~ ~1.0 ~ 2.565 1.425 2.565 0.09 34
tag @s add dl_caster
execute at @s anchored eyes positioned ^ ^ ^6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] run damage @s 38.0 minecraft:magic by @p[tag=dl_caster]
particle minecraft:end_rod ~ ~1 ~ 0.4 0.4 0.4 0.02 10
tag @s remove dl_caster
