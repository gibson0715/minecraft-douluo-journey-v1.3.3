title @s actionbar {"text":"◆ 海棠净化","color":"light_purple","bold":true}
playsound douluo:skill_support player @a ~ ~ ~ 1.15 1.0
effect clear @a[distance=..18.5] minecraft:poison
effect clear @a[distance=..18.5] minecraft:wither
effect clear @a[distance=..18.5] minecraft:slowness
effect clear @a[distance=..18.5] minecraft:weakness
effect clear @a[distance=..18.5] minecraft:blindness
effect clear @a[distance=..18.5] minecraft:nausea
effect clear @a[distance=..18.5] minecraft:hunger
effect clear @a[distance=..18.5] minecraft:levitation
effect clear @a[distance=..18.5] minecraft:mining_fatigue
effect give @a[distance=..18.5] minecraft:absorption 12 3 true
effect give @a[distance=..18.5] minecraft:speed 10 1 true
effect give @a[distance=..18.5] minecraft:regeneration 10 1 true
particle minecraft:dust 1.00 0.52 0.68 1.35 ~ ~1.0 ~ 3.8 1.0 3.8 0.08 75
particle minecraft:end_rod ~ ~1 ~ 3 1.2 3 0.1 30
particle minecraft:heart ~ ~1 ~ 2.8 1.2 2.8 0.04 20
tag @s add dl_caster
execute at @s anchored eyes positioned ^ ^ ^6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] run damage @s 30.0 minecraft:magic by @p[tag=dl_caster]
particle minecraft:end_rod ~ ~1 ~ 0.4 0.4 0.4 0.02 10
tag @s remove dl_caster
