tag @s add dl_caster
title @s actionbar {"text":"◆ 白虎流星雨","color":"aqua","bold":true}
function douluo:gameplay/skills/vfx_ult
playsound douluo:skill_metal player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.65 1.15
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..15.8] at @s run damage @s 90 minecraft:player_attack by @p[tag=dl_caster]
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..10.4] at @s run damage @s 25 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..15.8] minecraft:slowness 6 2 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..15.8] minecraft:weakness 6 2 true
execute at @s positioned ~4.8 ~1.0 ~0.0 run particle minecraft:dust 0.92 0.94 1.00 1.6 ~ ~ ~ 1.2 2.0 1.2 0.12 22
execute at @s positioned ~2.4 ~1.0 ~4.2 run particle minecraft:dust 0.92 0.94 1.00 1.6 ~ ~ ~ 1.2 2.0 1.2 0.12 22
execute at @s positioned ~-2.4 ~1.0 ~4.2 run particle minecraft:dust 0.92 0.94 1.00 1.6 ~ ~ ~ 1.2 2.0 1.2 0.12 22
execute at @s positioned ~-4.8 ~1.0 ~0.0 run particle minecraft:dust 0.92 0.94 1.00 1.6 ~ ~ ~ 1.2 2.0 1.2 0.12 22
execute at @s positioned ~-2.4 ~1.0 ~-4.2 run particle minecraft:dust 0.92 0.94 1.00 1.6 ~ ~ ~ 1.2 2.0 1.2 0.12 22
execute at @s positioned ~2.4 ~1.0 ~-4.2 run particle minecraft:dust 0.92 0.94 1.00 1.6 ~ ~ ~ 1.2 2.0 1.2 0.12 22
particle minecraft:dust 0.92 0.94 1.00 1.35 ~ ~1.2 ~ 4.8 2.0 4.8 0.08 100
execute at @s positioned ~6.2 ~0.3 ~0.0 run particle minecraft:dust 0.92 0.94 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 34
execute at @s positioned ~4.38 ~0.3 ~4.38 run particle minecraft:dust 0.92 0.94 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 34
execute at @s positioned ~0.0 ~0.3 ~6.2 run particle minecraft:dust 0.92 0.94 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 34
execute at @s positioned ~-4.38 ~0.3 ~4.38 run particle minecraft:dust 0.92 0.94 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 34
execute at @s positioned ~-6.2 ~0.3 ~0.0 run particle minecraft:dust 0.92 0.94 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 34
execute at @s positioned ~-4.38 ~0.3 ~-4.38 run particle minecraft:dust 0.92 0.94 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 34
execute at @s positioned ~-0.0 ~0.3 ~-6.2 run particle minecraft:dust 0.92 0.94 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 34
execute at @s positioned ~4.38 ~0.3 ~-4.38 run particle minecraft:dust 0.92 0.94 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 34
tag @s remove dl_caster
