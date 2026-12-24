tag @s add dl_caster
title @s actionbar {"text":"◆ 白虎魔神变","color":"aqua","bold":true}
playsound douluo:skill_metal player @a ~ ~ ~ 1.15 1.0
effect give @s minecraft:strength 16 3 true
effect give @s minecraft:speed 16 2 true
effect give @s minecraft:resistance 16 2 true
effect give @s minecraft:absorption 16 3 true
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..7.5] at @s run damage @s 150.0 minecraft:player_attack by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..7.5] minecraft:slowness 7 2 true
particle minecraft:dust 0.92 0.94 1.00 1.35 ~ ~1.0 ~ 2.85 1.4 2.85 0.08 50
particle minecraft:crit ~ ~1.0 ~ 2.565 1.425 2.565 0.09 34
tag @s remove dl_caster
