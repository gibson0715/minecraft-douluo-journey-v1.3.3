tag @s add dl_caster
title @s actionbar {"text":"◆ 神技·九心海棠·长生渡","color":"light_purple","bold":true}
playsound douluo:skill_support player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.75 1.1
effect clear @a[distance=..20] minecraft:poison
effect clear @a[distance=..20] minecraft:wither
effect clear @a[distance=..20] minecraft:slowness
effect clear @a[distance=..20] minecraft:weakness
effect clear @a[distance=..20] minecraft:blindness
effect clear @a[distance=..20] minecraft:nausea
effect clear @a[distance=..20] minecraft:hunger
effect clear @a[distance=..20] minecraft:levitation
effect clear @a[distance=..20] minecraft:mining_fatigue
effect give @a[distance=..20] minecraft:instant_health 1 5 true
effect give @a[distance=..20] minecraft:regeneration 20 5 true
effect give @a[distance=..20] minecraft:resistance 5 1 true
effect give @a[distance=..20] minecraft:absorption 20 7 true
effect give @a[distance=..20] minecraft:health_boost 20 5 true
effect give @a[distance=..20] minecraft:strength 20 4 true
effect give @a[distance=..20] minecraft:speed 20 4 true
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..11.0] at @s run damage @s 141.9 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..11.0] minecraft:slowness 12 4 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..11.0] minecraft:weakness 12 4 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..11.0] minecraft:glowing 12 0 true
particle minecraft:dust 1.00 0.52 0.68 1.35 ~ ~1.6 ~ 5.1 2.15 5.1 0.08 95
particle minecraft:totem_of_undying ~ ~1.0 ~ 4.59 2.55 4.59 0.09 74
execute at @s positioned ~5.9 ~0.3 ~0.0 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~4.17 ~0.3 ~4.17 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~0.0 ~0.3 ~5.9 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-4.17 ~0.3 ~4.17 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-5.9 ~0.3 ~0.0 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-4.17 ~0.3 ~-4.17 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-0.0 ~0.3 ~-5.9 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~4.17 ~0.3 ~-4.17 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s anchored eyes positioned ^ ^ ^1.7 run particle minecraft:dust 1.00 0.52 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^3.4 run particle minecraft:dust 1.00 0.52 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^5.1 run particle minecraft:dust 1.00 0.52 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^6.8 run particle minecraft:dust 1.00 0.52 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^8.5 run particle minecraft:dust 1.00 0.52 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^10.2 run particle minecraft:dust 1.00 0.52 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^11.9 run particle minecraft:dust 1.00 0.52 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^13.6 run particle minecraft:dust 1.00 0.52 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
tag @s remove dl_caster
