tag @s add dl_caster
title @s actionbar {"text":"◆ 幽冥百爪","color":"aqua","bold":true}
playsound douluo:skill_shadow player @a ~ ~ ~ 1.15 1.0
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..7.3] at @s run damage @s 56 minecraft:player_attack by @p[tag=dl_caster]
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..7.3] at @s run damage @s 11.5 minecraft:mob_attack by @p[tag=dl_caster]
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.1] at @s run damage @s 11.5 minecraft:magic by @p[tag=dl_caster]
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.1] at @s run damage @s 11.5 minecraft:player_attack by @p[tag=dl_caster]
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..9.1] at @s run damage @s 11.5 minecraft:magic by @p[tag=dl_caster]
effect give @s minecraft:speed 8 2 true
particle minecraft:dust 0.50 0.28 0.82 1.35 ~ ~1.0 ~ 2.0 1.2 2.0 0.08 45
particle minecraft:dust 0.50 0.28 0.82 1.35 ~ ~1.0 ~ 2.6 1.2 2.6 0.08 55
particle minecraft:sweep_attack ~ ~1 ~ 2.4 0.8 2.4 0 4
particle minecraft:crit ~ ~1 ~ 2 0.8 2 0.2 30
tag @s remove dl_caster
