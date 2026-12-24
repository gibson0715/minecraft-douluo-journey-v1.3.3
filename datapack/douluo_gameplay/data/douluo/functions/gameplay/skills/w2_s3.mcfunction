tag @s add dl_caster
title @s actionbar {"text":"◆ 龙之怒","color":"red","bold":true}
playsound douluo:skill_lightning player @a ~ ~ ~ 1.15 1.0
effect give @s minecraft:strength 12 2 true
effect give @s minecraft:speed 12 2 true
effect give @s minecraft:resistance 12 1 true
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..11.3] at @s run damage @s 82.9 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..11.3] minecraft:slowness 5 1 true
execute at @s positioned ~4.8 ~0.3 ~0.0 run particle minecraft:dust 0.35 0.62 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~3.39 ~0.3 ~3.39 run particle minecraft:dust 0.35 0.62 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~0.0 ~0.3 ~4.8 run particle minecraft:dust 0.35 0.62 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-3.39 ~0.3 ~3.39 run particle minecraft:dust 0.35 0.62 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-4.8 ~0.3 ~0.0 run particle minecraft:dust 0.35 0.62 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-3.39 ~0.3 ~-3.39 run particle minecraft:dust 0.35 0.62 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-0.0 ~0.3 ~-4.8 run particle minecraft:dust 0.35 0.62 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~3.39 ~0.3 ~-3.39 run particle minecraft:dust 0.35 0.62 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
particle minecraft:dust 0.35 0.62 1.00 1.35 ~ ~1.5 ~ 3.5 2.0 3.5 0.08 75
particle minecraft:electric_spark ~ ~1.5 ~ 4.0 1.8 4.0 0.2 60
tag @s remove dl_caster
