title @s actionbar {"text":"◆ 九宝真身","color":"light_purple","bold":true}
playsound douluo:skill_support player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.55 1.2
effect give @a[distance=..17] minecraft:strength 18 3 true
effect give @a[distance=..17] minecraft:speed 18 3 true
effect give @a[distance=..17] minecraft:resistance 18 3 true
effect give @a[distance=..17] minecraft:absorption 18 4 true
effect give @a[distance=..17] minecraft:regeneration 18 3 true
particle minecraft:dust 0.95 0.76 1.00 1.35 ~ ~1.24 ~ 3.75 1.7 3.75 0.08 68
particle minecraft:totem_of_undying ~ ~1.0 ~ 3.375 1.875 3.375 0.09 50
execute at @s positioned ~4.55 ~0.3 ~0.0 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~3.22 ~0.3 ~3.22 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~0.0 ~0.3 ~4.55 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-3.22 ~0.3 ~3.22 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-4.55 ~0.3 ~0.0 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-3.22 ~0.3 ~-3.22 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-0.0 ~0.3 ~-4.55 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~3.22 ~0.3 ~-3.22 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
tag @s add dl_caster
execute unless score @s dl_zhen_time matches 1.. run function douluo:gameplay/zhen/begin
execute at @s anchored eyes positioned ^ ^ ^6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] run damage @s 46.0 minecraft:magic by @p[tag=dl_caster]
particle minecraft:end_rod ~ ~1 ~ 0.4 0.4 0.4 0.02 10
tag @s remove dl_caster
