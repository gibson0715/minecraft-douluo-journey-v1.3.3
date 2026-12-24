tag @s add dl_caster
title @s actionbar {"text":"◆ 柔骨真身","color":"aqua","bold":true}
function douluo:gameplay/skills/vfx_ult
playsound douluo:skill_agile player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.65 1.15
effect give @s minecraft:speed 14 3 true
effect give @s minecraft:jump_boost 14 3 true
effect give @s minecraft:slow_falling 12 0 true
effect give @s minecraft:absorption 12 2 true
execute at @s rotated ~ 0 positioned ^ ^ ^8.8 run tp @s ~ ~ ~
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..12.2] at @s run damage @s 90 minecraft:player_attack by @p[tag=dl_caster]
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.6] at @s run damage @s 21.5 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..12.2] minecraft:slowness 8 2 true
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..10.4] at @s run tp @s ~ ~1.8 ~
execute at @s anchored eyes positioned ^ ^ ^2.4 run particle minecraft:dust 1.00 0.76 0.86 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
execute at @s anchored eyes positioned ^ ^ ^4.9 run particle minecraft:dust 1.00 0.76 0.86 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
execute at @s anchored eyes positioned ^ ^ ^7.4 run particle minecraft:dust 1.00 0.76 0.86 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
execute at @s anchored eyes positioned ^ ^ ^9.8 run particle minecraft:dust 1.00 0.76 0.86 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
execute at @s anchored eyes positioned ^ ^ ^12.2 run particle minecraft:dust 1.00 0.76 0.86 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
execute at @s positioned ~4.8 ~0.3 ~0.0 run particle minecraft:dust 1.00 0.76 0.86 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~3.39 ~0.3 ~3.39 run particle minecraft:dust 1.00 0.76 0.86 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~0.0 ~0.3 ~4.8 run particle minecraft:dust 1.00 0.76 0.86 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~-3.39 ~0.3 ~3.39 run particle minecraft:dust 1.00 0.76 0.86 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~-4.8 ~0.3 ~0.0 run particle minecraft:dust 1.00 0.76 0.86 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~-3.39 ~0.3 ~-3.39 run particle minecraft:dust 1.00 0.76 0.86 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~-0.0 ~0.3 ~-4.8 run particle minecraft:dust 1.00 0.76 0.86 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~3.39 ~0.3 ~-3.39 run particle minecraft:dust 1.00 0.76 0.86 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
particle minecraft:dust 1.00 0.76 0.86 1.35 ~ ~1.0 ~ 4.6 1.6 4.6 0.08 90
particle minecraft:cloud ~ ~0.4 ~ 4 0.5 4 0.06 55
tag @s remove dl_caster
