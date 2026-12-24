tag @s add dl_caster
title @s actionbar {"text":"◆ 嗜血蛛刺","color":"green","bold":true}
playsound douluo:skill_poison player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.55 1.2
execute at @s anchored eyes positioned ^ ^ ^4.0 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..3.0] run damage @s 69.5 minecraft:player_attack by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^9.0 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..3.4] run damage @s 162 minecraft:player_attack by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..9.0] minecraft:wither 8 3 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..9.0] minecraft:poison 12 4 true
effect give @s minecraft:regeneration 16 3 true
particle minecraft:dust 0.58 0.16 0.68 1.35 ~ ~1.24 ~ 3.75 1.7 3.75 0.08 68
particle minecraft:item_slime ~ ~1.0 ~ 3.375 1.875 3.375 0.09 50
execute at @s positioned ~4.55 ~0.3 ~0.0 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~3.22 ~0.3 ~3.22 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~0.0 ~0.3 ~4.55 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-3.22 ~0.3 ~3.22 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-4.55 ~0.3 ~0.0 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-3.22 ~0.3 ~-3.22 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-0.0 ~0.3 ~-4.55 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~3.22 ~0.3 ~-3.22 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
tag @s remove dl_caster
