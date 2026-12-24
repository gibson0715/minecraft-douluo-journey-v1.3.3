tag @s add dl_caster
title @s actionbar {"text":"◆ 凤凰啸天击","color":"red","bold":true}
playsound douluo:skill_fire player @a ~ ~ ~ 1.15 1.0
tp @s ^ ^4.2 ^-1.0
effect give @s minecraft:slow_falling 8 0 true
effect give @s minecraft:fire_resistance 10 0 true
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..10.4,limit=6] at @s run damage @s 60 minecraft:on_fire by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^14 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..6] run damage @s 16 minecraft:magic by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^2.3 run particle minecraft:dust 1.00 0.38 0.12 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 14
execute at @s anchored eyes positioned ^ ^ ^4.5 run particle minecraft:dust 1.00 0.38 0.12 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 14
execute at @s anchored eyes positioned ^ ^ ^6.8 run particle minecraft:dust 1.00 0.38 0.12 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 14
execute at @s anchored eyes positioned ^ ^ ^9.1 run particle minecraft:dust 1.00 0.38 0.12 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 14
execute at @s anchored eyes positioned ^ ^ ^11.4 run particle minecraft:dust 1.00 0.38 0.12 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 14
execute at @s anchored eyes positioned ^ ^ ^13.7 run particle minecraft:dust 1.00 0.38 0.12 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 14
particle minecraft:dust 1.00 0.38 0.12 1.35 ~ ~0.5 ~ 3.4 1.0 3.4 0.08 65
particle minecraft:flame ~ ~0.7 ~ 3.6 1.2 3.6 0.1 60
tag @s remove dl_caster
