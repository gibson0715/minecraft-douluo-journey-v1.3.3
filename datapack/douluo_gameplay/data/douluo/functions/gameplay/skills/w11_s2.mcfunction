tag @s add dl_caster
title @s actionbar {"text":"◆ 死亡毒刺","color":"green","bold":true}
playsound douluo:skill_poison player @a ~ ~ ~ 1.15 1.0
execute at @s anchored eyes positioned ^ ^ ^8.8 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..2.2] run damage @s 22.5 minecraft:magic by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^19.2 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..3.4] run damage @s 42 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..20.3] minecraft:poison 10 3 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..20.3] minecraft:slowness 6 2 true
execute at @s anchored eyes positioned ^ ^ ^1.9 run particle minecraft:dust 0.58 0.16 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^3.9 run particle minecraft:dust 0.58 0.16 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^5.8 run particle minecraft:dust 0.58 0.16 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^7.7 run particle minecraft:dust 0.58 0.16 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^9.6 run particle minecraft:dust 0.58 0.16 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^11.5 run particle minecraft:dust 0.58 0.16 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^13.5 run particle minecraft:dust 0.58 0.16 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^15.4 run particle minecraft:dust 0.58 0.16 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^17.3 run particle minecraft:dust 0.58 0.16 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
execute at @s anchored eyes positioned ^ ^ ^19.2 run particle minecraft:dust 0.58 0.16 0.68 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 10
particle minecraft:dust 0.58 0.16 0.68 1.35 ~ ~1.0 ~ 1.6 1.3 1.6 0.08 45
particle minecraft:item_slime ~ ~1.0 ~ 1.8 1.2 1.8 0.07 35
tag @s remove dl_caster
