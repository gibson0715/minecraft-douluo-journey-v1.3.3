title @s actionbar {"text":"◆ 浴火重生","color":"red","bold":true}
playsound douluo:skill_fire player @a ~ ~ ~ 1.15 1.0
effect give @s minecraft:instant_health 1 2 true
effect give @s minecraft:regeneration 10 2 true
effect give @s minecraft:fire_resistance 24 0 true
effect give @s minecraft:absorption 12 2 true
effect clear @s minecraft:wither
effect clear @s minecraft:poison
execute at @s rotated ~ 0 positioned ^ ^ ^8.8 run summon minecraft:area_effect_cloud ~ ~1 ~ {Duration:140,WaitTime:0,ReapplicationDelay:2147483647,Radius:3.4f,RadiusPerTick:0f,Tags:["dl_cl","dl_cl_104"],Particle:"minecraft:entity_effect",Color:5926017}
execute at @s rotated ~ 0 positioned ^ ^ ^8.8 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_104,distance=..1.5,sort=nearest,limit=1] run scoreboard players set @s dl_cl_id 104
execute at @s rotated ~ 0 positioned ^ ^ ^8.8 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_104,distance=..1.5,sort=nearest,limit=1] run scoreboard players operation @s dl_cl_owner = @p[tag=dl_caster] dl_pid
particle minecraft:dust 1.00 0.38 0.12 1.35 ~ ~1.2 ~ 2.2 1.8 2.2 0.08 80
particle minecraft:flame ~ ~1.4 ~ 1.8 1.6 1.8 0.07 55
execute at @s positioned ~3.2 ~0.2 ~0.0 run particle minecraft:dust 1.00 0.38 0.12 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~1.6 ~0.2 ~2.77 run particle minecraft:dust 1.00 0.38 0.12 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~-1.6 ~0.2 ~2.77 run particle minecraft:dust 1.00 0.38 0.12 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~-3.2 ~0.2 ~0.0 run particle minecraft:dust 1.00 0.38 0.12 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~-1.6 ~0.2 ~-2.77 run particle minecraft:dust 1.00 0.38 0.12 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
execute at @s positioned ~1.6 ~0.2 ~-2.77 run particle minecraft:dust 1.00 0.38 0.12 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 26
tag @s add dl_caster
execute at @s anchored eyes positioned ^ ^ ^6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] run damage @s 30.0 minecraft:magic by @p[tag=dl_caster]
particle minecraft:end_rod ~ ~1 ~ 0.4 0.4 0.4 0.02 10
tag @s remove dl_caster
