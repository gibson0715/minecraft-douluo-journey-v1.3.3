tag @s add dl_caster
title @s actionbar {"text":"◆ 九心领域·万花朝圣","color":"light_purple","bold":true}
playsound douluo:skill_support player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.55 1.2
effect clear @a[distance=..18] minecraft:poison
effect clear @a[distance=..18] minecraft:wither
effect clear @a[distance=..18] minecraft:slowness
effect clear @a[distance=..18] minecraft:weakness
effect clear @a[distance=..18] minecraft:blindness
effect clear @a[distance=..18] minecraft:nausea
effect clear @a[distance=..18] minecraft:hunger
effect clear @a[distance=..18] minecraft:levitation
effect clear @a[distance=..18] minecraft:mining_fatigue
effect give @a[distance=..18] minecraft:instant_health 1 4 true
effect give @a[distance=..18] minecraft:regeneration 18 4 true
effect give @a[distance=..18] minecraft:resistance 18 4 true
effect give @a[distance=..18] minecraft:absorption 18 5 true
effect give @a[distance=..18] minecraft:speed 18 3 true
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..10.0] at @s run damage @s 64.5 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..10.0] minecraft:slowness 10 4 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..10.0] minecraft:weakness 10 4 true
particle minecraft:dust 1.00 0.52 0.68 1.35 ~ ~1.48 ~ 4.65 2.0 4.65 0.08 86
particle minecraft:totem_of_undying ~ ~1.0 ~ 4.1850000000000005 2.325 4.1850000000000005 0.09 66
execute at @s positioned ~5.45 ~0.3 ~0.0 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~3.85 ~0.3 ~3.85 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~0.0 ~0.3 ~5.45 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-3.85 ~0.3 ~3.85 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-5.45 ~0.3 ~0.0 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-3.85 ~0.3 ~-3.85 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-0.0 ~0.3 ~-5.45 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~3.85 ~0.3 ~-3.85 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s anchored eyes positioned ^ ^ ^1.7 run particle minecraft:dust 1.00 0.52 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^3.4 run particle minecraft:dust 1.00 0.52 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^5.1 run particle minecraft:dust 1.00 0.52 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^6.8 run particle minecraft:dust 1.00 0.52 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^8.5 run particle minecraft:dust 1.00 0.52 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^10.2 run particle minecraft:dust 1.00 0.52 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^11.9 run particle minecraft:dust 1.00 0.52 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^13.6 run particle minecraft:dust 1.00 0.52 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
tag @s remove dl_caster
