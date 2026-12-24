title @s actionbar {"text":"◆ 七宝琉璃真身","color":"light_purple","bold":true}
function douluo:gameplay/skills/vfx_ult
playsound douluo:skill_support player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.65 1.15
effect give @a[distance=..22.1] minecraft:strength 16 2 true
effect give @a[distance=..22.1] minecraft:speed 16 2 true
effect give @a[distance=..22.1] minecraft:resistance 16 2 true
effect give @a[distance=..22.1] minecraft:absorption 16 4 true
effect give @a[distance=..22.1] minecraft:regeneration 14 2 true
particle minecraft:dust 0.95 0.76 1.00 1.35 ~ ~1.2 ~ 4.8 1.1 4.8 0.08 105
particle minecraft:totem_of_undying ~ ~1 ~ 4 1.4 4 0.12 55
execute at @s positioned ~6.2 ~0.3 ~0.0 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~5.02 ~0.3 ~3.64 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~1.92 ~0.3 ~5.9 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~-1.92 ~0.3 ~5.9 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~-5.02 ~0.3 ~3.64 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~-6.2 ~0.3 ~0.0 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~-5.02 ~0.3 ~-3.64 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~-1.92 ~0.3 ~-5.9 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~1.92 ~0.3 ~-5.9 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
execute at @s positioned ~5.02 ~0.3 ~-3.64 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 32
tag @s add dl_caster
execute unless score @s dl_zhen_time matches 1.. run function douluo:gameplay/zhen/begin
execute at @s anchored eyes positioned ^ ^ ^6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] run damage @s 34.0 minecraft:magic by @p[tag=dl_caster]
particle minecraft:end_rod ~ ~1 ~ 0.4 0.4 0.4 0.02 10
tag @s remove dl_caster
