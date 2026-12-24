tag @s add dl_caster
title @s actionbar {"text":"◆ 复制镜像肠","color":"gold","bold":true}
playsound douluo:skill_food player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.55 1.2
effect give @a[distance=..17] minecraft:strength 16 3 true
effect give @a[distance=..17] minecraft:resistance 16 3 true
effect give @a[distance=..17] minecraft:speed 16 3 true
effect give @a[distance=..17] minecraft:absorption 16 4 true
effect give @a[distance=..17] minecraft:regeneration 16 3 true
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.0] at @s run damage @s 42.0 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.0] minecraft:glowing 10 0 true
particle minecraft:dust 0.92 0.58 0.32 1.35 ~ ~1.24 ~ 3.75 1.7 3.75 0.08 68
particle minecraft:heart ~ ~1.0 ~ 3.375 1.875 3.375 0.09 50
execute at @s positioned ~4.55 ~0.3 ~0.0 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~3.22 ~0.3 ~3.22 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~0.0 ~0.3 ~4.55 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-3.22 ~0.3 ~3.22 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-4.55 ~0.3 ~0.0 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-3.22 ~0.3 ~-3.22 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-0.0 ~0.3 ~-4.55 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~3.22 ~0.3 ~-3.22 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
tag @s remove dl_caster
