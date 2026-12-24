title @s actionbar {"text":"◆ 防御增幅","color":"light_purple","bold":true}
playsound douluo:skill_support player @a ~ ~ ~ 1.15 1.0
effect give @a[distance=..18.5] minecraft:resistance 14 2 true
effect give @a[distance=..18.5] minecraft:absorption 14 3 true
particle minecraft:dust 0.95 0.76 1.00 1.35 ~ ~1.0 ~ 3.4 1.0 3.4 0.08 70
particle minecraft:totem_of_undying ~ ~1 ~ 2.4 1.1 2.4 0.1 24
execute at @s positioned ~4.2 ~0.25 ~0.0 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 20
execute at @s positioned ~2.1 ~0.25 ~3.64 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 20
execute at @s positioned ~-2.1 ~0.25 ~3.64 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 20
execute at @s positioned ~-4.2 ~0.25 ~0.0 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 20
execute at @s positioned ~-2.1 ~0.25 ~-3.64 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 20
execute at @s positioned ~2.1 ~0.25 ~-3.64 run particle minecraft:dust 0.95 0.76 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 20
