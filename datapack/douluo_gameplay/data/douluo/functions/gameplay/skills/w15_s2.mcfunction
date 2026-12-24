title @s actionbar {"text":"◆ 解毒大香肠","color":"gold","bold":true}
playsound douluo:skill_food player @a ~ ~ ~ 1.15 1.0
effect clear @a[distance=..16.7] minecraft:poison
effect clear @a[distance=..16.7] minecraft:wither
effect clear @a[distance=..16.7] minecraft:nausea
effect clear @a[distance=..16.7] minecraft:hunger
effect clear @a[distance=..16.7] minecraft:weakness
effect give @a[distance=..16.7] minecraft:regeneration 8 1 true
effect give @a[distance=..16.7] minecraft:saturation 1 1 true
particle minecraft:dust 0.92 0.58 0.32 1.35 ~ ~0.9 ~ 3.0 0.8 3.0 0.08 60
particle minecraft:happy_villager ~ ~1 ~ 2.2 1 2.2 0.05 24
