title @s actionbar {"text":"◆ 坚挺金苍蝇","color":"gold","bold":true}
playsound douluo:skill_food player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.55 1.2
effect clear @a[distance=..17] minecraft:poison
effect clear @a[distance=..17] minecraft:wither
effect clear @a[distance=..17] minecraft:slowness
effect clear @a[distance=..17] minecraft:weakness
effect clear @a[distance=..17] minecraft:blindness
effect clear @a[distance=..17] minecraft:nausea
effect clear @a[distance=..17] minecraft:hunger
effect clear @a[distance=..17] minecraft:levitation
effect clear @a[distance=..17] minecraft:mining_fatigue
effect give @a[distance=..17] minecraft:resistance 6 1 true
effect give @a[distance=..17] minecraft:absorption 18 5 true
effect give @a[distance=..17] minecraft:regeneration 18 4 true
effect give @a[distance=..17] minecraft:health_boost 18 4 true
particle minecraft:dust 0.92 0.58 0.32 1.35 ~ ~1.3599999999999999 ~ 4.2 1.8499999999999999 4.2 0.08 77
particle minecraft:heart ~ ~1.0 ~ 3.7800000000000002 2.1 3.7800000000000002 0.09 58
execute at @s positioned ~5.0 ~0.3 ~0.0 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~3.54 ~0.3 ~3.54 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~0.0 ~0.3 ~5.0 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-3.54 ~0.3 ~3.54 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-5.0 ~0.3 ~0.0 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-3.54 ~0.3 ~-3.54 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-0.0 ~0.3 ~-5.0 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~3.54 ~0.3 ~-3.54 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s anchored eyes positioned ^ ^ ^1.7 run particle minecraft:dust 0.92 0.58 0.32 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^3.4 run particle minecraft:dust 0.92 0.58 0.32 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^5.1 run particle minecraft:dust 0.92 0.58 0.32 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^6.8 run particle minecraft:dust 0.92 0.58 0.32 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^8.5 run particle minecraft:dust 0.92 0.58 0.32 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^10.2 run particle minecraft:dust 0.92 0.58 0.32 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^11.9 run particle minecraft:dust 0.92 0.58 0.32 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^13.6 run particle minecraft:dust 0.92 0.58 0.32 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
tag @s add dl_caster
execute at @s anchored eyes positioned ^ ^ ^6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] run damage @s 50.0 minecraft:magic by @p[tag=dl_caster]
particle minecraft:end_rod ~ ~1 ~ 0.4 0.4 0.4 0.02 10
tag @s remove dl_caster
