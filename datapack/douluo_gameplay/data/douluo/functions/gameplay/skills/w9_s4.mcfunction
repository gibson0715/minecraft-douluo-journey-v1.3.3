tag @s add dl_caster
title @s actionbar {"text":"◆ 幽冥灵猫真身","color":"aqua","bold":true}
function douluo:gameplay/skills/vfx_ult
playsound douluo:skill_shadow player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.65 1.15
effect give @s minecraft:invisibility 12 0 true
effect give @s minecraft:speed 14 3 true
effect give @s minecraft:jump_boost 12 2 true
effect give @s minecraft:absorption 12 2 true
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14] at @s run damage @s 90 minecraft:player_attack by @p[tag=dl_caster]
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.6] at @s run damage @s 24 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14] minecraft:weakness 8 2 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14] minecraft:blindness 6 2 true
execute at @s positioned ~4.8 ~0.3 ~0.0 run particle minecraft:dust 0.50 0.28 0.82 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~3.88 ~0.3 ~2.82 run particle minecraft:dust 0.50 0.28 0.82 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~1.48 ~0.3 ~4.57 run particle minecraft:dust 0.50 0.28 0.82 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-1.48 ~0.3 ~4.57 run particle minecraft:dust 0.50 0.28 0.82 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-3.88 ~0.3 ~2.82 run particle minecraft:dust 0.50 0.28 0.82 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-4.8 ~0.3 ~0.0 run particle minecraft:dust 0.50 0.28 0.82 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-3.88 ~0.3 ~-2.82 run particle minecraft:dust 0.50 0.28 0.82 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-1.48 ~0.3 ~-4.57 run particle minecraft:dust 0.50 0.28 0.82 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~1.48 ~0.3 ~-4.57 run particle minecraft:dust 0.50 0.28 0.82 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~3.88 ~0.3 ~-2.82 run particle minecraft:dust 0.50 0.28 0.82 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
particle minecraft:dust 0.50 0.28 0.82 1.35 ~ ~1.2 ~ 4.8 1.8 4.8 0.08 95
particle minecraft:sweep_attack ~ ~1 ~ 5 1.1 5 0 10
particle minecraft:smoke ~ ~1 ~ 4 1.5 4 0.08 60
tag @s remove dl_caster
