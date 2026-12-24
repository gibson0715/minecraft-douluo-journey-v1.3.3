title @s actionbar {"text":"◆ 攻击增幅·五曰攻","color":"light_purple","bold":true}
playsound douluo:skill_support player @a ~ ~ ~ 1.15 1.0
effect give @a[distance=..16] minecraft:strength 16 3 true
particle minecraft:dust 0.95 0.76 1.00 1.35 ~ ~1.0 ~ 2.85 1.4 2.85 0.08 50
particle minecraft:totem_of_undying ~ ~1.0 ~ 2.565 1.425 2.565 0.09 34
tag @s add dl_caster
execute at @s anchored eyes positioned ^ ^ ^6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] run damage @s 38.0 minecraft:magic by @p[tag=dl_caster]
particle minecraft:end_rod ~ ~1 ~ 0.4 0.4 0.4 0.02 10
tag @s remove dl_caster
