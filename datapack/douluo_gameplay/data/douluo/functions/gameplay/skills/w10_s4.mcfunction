tag @s add dl_caster
execute unless score @s dl_zhen_time matches 1.. run function douluo:gameplay/zhen/begin
title @s actionbar {"text":"◆ 奇茸通天菊真身","color":"red","bold":true}
function douluo:gameplay/skills/vfx_ult
playsound douluo:skill_holy player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.65 1.15
effect give @a[distance=..16.7] minecraft:instant_health 1 2 true
effect give @a[distance=..16.7] minecraft:absorption 14 3 true
effect give @a[distance=..16.7] minecraft:strength 12 2 true
effect give @a[distance=..16.7] minecraft:speed 12 2 true
effect give @a[distance=..16.7] minecraft:regeneration 12 2 true
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..15.8] at @s run damage @s 110.9 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..15.8] minecraft:slowness 8 2 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..15.8] minecraft:weakness 8 2 true
particle minecraft:dust 1.00 0.80 0.28 1.35 ~ ~1.2 ~ 4.8 1.3 4.8 0.08 105
particle minecraft:end_rod ~ ~1 ~ 4 1.6 4 0.12 55
execute at @s positioned ~6.0 ~0.3 ~0.0 run particle minecraft:dust 1.00 0.80 0.28 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~4.85 ~0.3 ~3.53 run particle minecraft:dust 1.00 0.80 0.28 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~1.85 ~0.3 ~5.71 run particle minecraft:dust 1.00 0.80 0.28 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~-1.85 ~0.3 ~5.71 run particle minecraft:dust 1.00 0.80 0.28 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~-4.85 ~0.3 ~3.53 run particle minecraft:dust 1.00 0.80 0.28 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~-6.0 ~0.3 ~0.0 run particle minecraft:dust 1.00 0.80 0.28 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~-4.85 ~0.3 ~-3.53 run particle minecraft:dust 1.00 0.80 0.28 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~-1.85 ~0.3 ~-5.71 run particle minecraft:dust 1.00 0.80 0.28 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~1.85 ~0.3 ~-5.71 run particle minecraft:dust 1.00 0.80 0.28 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~4.85 ~0.3 ~-3.53 run particle minecraft:dust 1.00 0.80 0.28 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
tag @s remove dl_caster
