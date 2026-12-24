tag @s add dl_caster
title @s actionbar {"text":"◆ 毒牙噬咬","color":"green","bold":true}
playsound douluo:skill_poison player @a ~ ~ ~ 1.15 1.0
execute at @s anchored eyes positioned ^ ^ ^4.5 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..3.6] run damage @s 30 minecraft:magic by @p[tag=dl_caster]
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..7.3] at @s run damage @s 12.5 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..7.7] minecraft:poison 8 2 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..7.7] minecraft:slowness 5 1 true
particle minecraft:dust 0.28 0.92 0.38 1.35 ~ ~0.8 ~ 1.8 1.2 1.8 0.08 45
particle minecraft:item_slime ~ ~0.8 ~ 1.6 0.8 1.6 0.05 30
tag @s remove dl_caster
