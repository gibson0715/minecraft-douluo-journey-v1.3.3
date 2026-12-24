tag @s add dl_caster
execute unless score @s dl_zhen_time matches 1.. run function douluo:gameplay/zhen/begin
title @s actionbar {"text":"◆ 六翼天使真身","color":"red","bold":true}
function douluo:gameplay/skills/vfx_ult
playsound douluo:skill_holy player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.65 1.15
effect give @a[distance=..18.5] minecraft:instant_health 1 2 true
effect give @a[distance=..18.5] minecraft:regeneration 12 2 true
effect give @a[distance=..18.5] minecraft:resistance 12 2 true
effect give @a[distance=..18.5] minecraft:absorption 12 3 true
effect clear @a[distance=..18.5] minecraft:poison
effect clear @a[distance=..18.5] minecraft:wither
effect clear @a[distance=..18.5] minecraft:slowness
effect clear @a[distance=..18.5] minecraft:weakness
effect clear @a[distance=..18.5] minecraft:blindness
effect clear @a[distance=..18.5] minecraft:nausea
effect clear @a[distance=..18.5] minecraft:hunger
effect clear @a[distance=..18.5] minecraft:levitation
effect clear @a[distance=..18.5] minecraft:mining_fatigue
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..15.8] at @s run damage @s 110.9 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..15.8,tag=!dl_soulbeast] minecraft:glowing 12 0 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..15.8] minecraft:weakness 8 2 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..15.8] minecraft:slowness 6 2 true
particle minecraft:dust 1.00 0.88 0.48 1.35 ~ ~1.4 ~ 4.8 1.5 4.8 0.08 110
particle minecraft:end_rod ~ ~1.2 ~ 4.2 1.8 4.2 0.12 70
execute at @s positioned ~6.0 ~0.3 ~0.0 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~4.24 ~0.3 ~4.24 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~0.0 ~0.3 ~6.0 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~-4.24 ~0.3 ~4.24 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~-6.0 ~0.3 ~0.0 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~-4.24 ~0.3 ~-4.24 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~-0.0 ~0.3 ~-6.0 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~4.24 ~0.3 ~-4.24 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
tag @s remove dl_caster
