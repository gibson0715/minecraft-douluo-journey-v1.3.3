tag @s add dl_caster
title @s actionbar {"text":"◆ 奇茸飞针","color":"red","bold":true}
playsound douluo:skill_holy player @a ~ ~ ~ 1.15 1.0
execute at @s anchored eyes positioned ^ ^ ^5.2 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..2.1] run damage @s 15 minecraft:magic by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^10.5 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..2.4] run damage @s 17.5 minecraft:magic by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^17.5 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..3.3] run damage @s 46 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..18.5] minecraft:slowness 4 1 true
execute at @s anchored eyes positioned ^ ^ ^1.9 run particle minecraft:dust 1.00 0.80 0.28 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
execute at @s anchored eyes positioned ^ ^ ^3.9 run particle minecraft:dust 1.00 0.80 0.28 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
execute at @s anchored eyes positioned ^ ^ ^5.8 run particle minecraft:dust 1.00 0.80 0.28 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
execute at @s anchored eyes positioned ^ ^ ^7.7 run particle minecraft:dust 1.00 0.80 0.28 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
execute at @s anchored eyes positioned ^ ^ ^9.6 run particle minecraft:dust 1.00 0.80 0.28 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
execute at @s anchored eyes positioned ^ ^ ^11.5 run particle minecraft:dust 1.00 0.80 0.28 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
execute at @s anchored eyes positioned ^ ^ ^13.5 run particle minecraft:dust 1.00 0.80 0.28 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
execute at @s anchored eyes positioned ^ ^ ^15.4 run particle minecraft:dust 1.00 0.80 0.28 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
execute at @s anchored eyes positioned ^ ^ ^17.3 run particle minecraft:dust 1.00 0.80 0.28 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
execute at @s anchored eyes positioned ^ ^ ^19.2 run particle minecraft:dust 1.00 0.80 0.28 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
particle minecraft:end_rod ~ ~1.2 ~ 1.5 1.2 1.5 0.08 24
tag @s remove dl_caster
