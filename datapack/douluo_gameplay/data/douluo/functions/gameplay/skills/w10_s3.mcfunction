tag @s add dl_caster
title @s actionbar {"text":"◆ 金蕊花阵","color":"red","bold":true}
playsound douluo:skill_holy player @a ~ ~ ~ 1.15 1.0
effect give @a[distance=..14.9] minecraft:strength 10 2 true
effect give @a[distance=..14.9] minecraft:speed 10 1 true
effect give @a[distance=..14.9] minecraft:regeneration 10 1 true
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14] at @s run damage @s 82.9 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14] minecraft:slowness 6 2 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14] minecraft:weakness 6 1 true
particle minecraft:dust 1.00 0.80 0.28 1.35 ~ ~0.9 ~ 3.8 1.0 3.8 0.08 80
execute at @s positioned ~4.8 ~0.25 ~0.0 run particle minecraft:dust 1.00 0.80 0.28 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~3.39 ~0.25 ~3.39 run particle minecraft:dust 1.00 0.80 0.28 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~0.0 ~0.25 ~4.8 run particle minecraft:dust 1.00 0.80 0.28 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~-3.39 ~0.25 ~3.39 run particle minecraft:dust 1.00 0.80 0.28 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~-4.8 ~0.25 ~0.0 run particle minecraft:dust 1.00 0.80 0.28 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~-3.39 ~0.25 ~-3.39 run particle minecraft:dust 1.00 0.80 0.28 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~-0.0 ~0.25 ~-4.8 run particle minecraft:dust 1.00 0.80 0.28 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~3.39 ~0.25 ~-3.39 run particle minecraft:dust 1.00 0.80 0.28 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
particle minecraft:end_rod ~ ~1.0 ~ 3.6 1.2 3.6 0.06 35
tag @s remove dl_caster
