title @s actionbar {"text":"◆ 超越极限墨绿肠","color":"gold","bold":true}
playsound douluo:skill_food player @a ~ ~ ~ 1.15 1.0
effect clear @a[distance=..16] minecraft:poison
effect clear @a[distance=..16] minecraft:wither
effect clear @a[distance=..16] minecraft:slowness
effect clear @a[distance=..16] minecraft:weakness
effect clear @a[distance=..16] minecraft:blindness
effect clear @a[distance=..16] minecraft:nausea
effect clear @a[distance=..16] minecraft:hunger
effect clear @a[distance=..16] minecraft:levitation
effect clear @a[distance=..16] minecraft:mining_fatigue
effect give @a[distance=..16] minecraft:strength 16 3 true
effect give @a[distance=..16] minecraft:speed 16 3 true
effect give @a[distance=..16] minecraft:absorption 16 4 true
effect give @a[distance=..16] minecraft:regeneration 15 2 true
particle minecraft:dust 0.92 0.58 0.32 1.35 ~ ~1.12 ~ 3.3 1.5499999999999998 3.3 0.08 59
particle minecraft:heart ~ ~1.0 ~ 2.9699999999999998 1.65 2.9699999999999998 0.09 42
execute at @s anchored eyes positioned ^ ^ ^1.7 run particle minecraft:dust 0.92 0.58 0.32 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^3.4 run particle minecraft:dust 0.92 0.58 0.32 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^5.1 run particle minecraft:dust 0.92 0.58 0.32 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^6.8 run particle minecraft:dust 0.92 0.58 0.32 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^8.5 run particle minecraft:dust 0.92 0.58 0.32 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^10.2 run particle minecraft:dust 0.92 0.58 0.32 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^11.9 run particle minecraft:dust 0.92 0.58 0.32 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
tag @s add dl_caster
execute at @s anchored eyes positioned ^ ^ ^6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] run damage @s 42.0 minecraft:magic by @p[tag=dl_caster]
particle minecraft:end_rod ~ ~1 ~ 0.4 0.4 0.4 0.02 10
tag @s remove dl_caster
