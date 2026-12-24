tag @s add dl_caster
title @s actionbar {"text":"◆ 蛇皇威慑","color":"green","bold":true}
playsound douluo:skill_poison player @a ~ ~ ~ 1.15 1.0
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14.9] at @s run damage @s 73.4 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14.9] minecraft:weakness 10 2 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14.9] minecraft:slowness 7 3 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14.9] minecraft:poison 6 1 true
effect give @s minecraft:speed 10 1 true
effect give @s minecraft:resistance 10 1 true
execute at @s positioned ~5.0 ~0.3 ~0.0 run particle minecraft:dust 0.28 0.92 0.38 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~3.54 ~0.3 ~3.54 run particle minecraft:dust 0.28 0.92 0.38 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~0.0 ~0.3 ~5.0 run particle minecraft:dust 0.28 0.92 0.38 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~-3.54 ~0.3 ~3.54 run particle minecraft:dust 0.28 0.92 0.38 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~-5.0 ~0.3 ~0.0 run particle minecraft:dust 0.28 0.92 0.38 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~-3.54 ~0.3 ~-3.54 run particle minecraft:dust 0.28 0.92 0.38 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~-0.0 ~0.3 ~-5.0 run particle minecraft:dust 0.28 0.92 0.38 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~3.54 ~0.3 ~-3.54 run particle minecraft:dust 0.28 0.92 0.38 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
particle minecraft:dust 0.28 0.92 0.38 1.35 ~ ~1.0 ~ 4.2 1.4 4.2 0.08 75
particle minecraft:item_slime ~ ~1.0 ~ 4.2 1.2 4.2 0.08 45
tag @s remove dl_caster
