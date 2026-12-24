tag @s add dl_caster
title @s actionbar {"text":"◆ 圣光普照","color":"red","bold":true}
playsound douluo:skill_holy player @a ~ ~ ~ 1.15 1.0
effect give @a[distance=..16.7] minecraft:instant_health 1 2 true
effect give @a[distance=..16.7] minecraft:regeneration 10 1 true
effect clear @a[distance=..16.7] minecraft:poison
effect clear @a[distance=..16.7] minecraft:wither
effect clear @a[distance=..16.7] minecraft:blindness
effect clear @a[distance=..16.7] minecraft:weakness
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14] at @s run damage @s 82.9 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14,tag=!dl_soulbeast] minecraft:glowing 10 0 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14] minecraft:weakness 6 1 true
particle minecraft:dust 1.00 0.88 0.48 1.35 ~ ~1.2 ~ 3.8 1.2 3.8 0.08 80
particle minecraft:end_rod ~ ~1 ~ 3.0 1.5 3.0 0.1 40
execute at @s positioned ~4.6 ~0.25 ~0.0 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~2.3 ~0.25 ~3.98 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-2.3 ~0.25 ~3.98 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-4.6 ~0.25 ~0.0 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-2.3 ~0.25 ~-3.98 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~2.3 ~0.25 ~-3.98 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
tag @s remove dl_caster
