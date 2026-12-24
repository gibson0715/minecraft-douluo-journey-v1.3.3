tag @s add dl_caster
title @s actionbar {"text":"◆ 乱披风锤法","color":"red","bold":true}
playsound douluo:skill_metal player @a ~ ~ ~ 1.15 1.0
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..7.7] at @s run damage @s 13.5 minecraft:player_attack by @p[tag=dl_caster]
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.8] at @s run damage @s 17 minecraft:mob_attack by @p[tag=dl_caster]
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..9.9] at @s run damage @s 20 minecraft:magic by @p[tag=dl_caster]
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..10.9] at @s run damage @s 74 minecraft:player_attack by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..10.9] minecraft:slowness 6 2 true
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.8] at @s run tp @s ~ ~1.2 ~
particle minecraft:dust 0.95 0.72 0.22 1.35 ~ ~0.8 ~ 2.6 1.4 2.6 0.08 60
particle minecraft:dust 0.95 0.72 0.22 1.35 ~ ~0.9 ~ 3.2 1.5 3.2 0.08 70
particle minecraft:dust 0.95 0.72 0.22 1.35 ~ ~1.0 ~ 3.8 1.6 3.8 0.08 80
particle minecraft:crit ~ ~1 ~ 3.5 1 3.5 0.16 45
execute at @s positioned ~4.2 ~0.25 ~0.0 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 22
execute at @s positioned ~1.3 ~0.25 ~3.99 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 22
execute at @s positioned ~-3.4 ~0.25 ~2.47 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 22
execute at @s positioned ~-3.4 ~0.25 ~-2.47 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 22
execute at @s positioned ~1.3 ~0.25 ~-3.99 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 22
tag @s remove dl_caster
