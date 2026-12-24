title @s actionbar {"text":"◆ 极品香肠盛宴","color":"gold","bold":true}
function douluo:gameplay/skills/vfx_ult
playsound douluo:skill_food player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.65 1.15
effect clear @a[distance=..18.5] minecraft:poison
effect clear @a[distance=..18.5] minecraft:wither
effect clear @a[distance=..18.5] minecraft:slowness
effect clear @a[distance=..18.5] minecraft:weakness
effect clear @a[distance=..18.5] minecraft:blindness
effect clear @a[distance=..18.5] minecraft:nausea
effect clear @a[distance=..18.5] minecraft:hunger
effect clear @a[distance=..18.5] minecraft:levitation
effect clear @a[distance=..18.5] minecraft:mining_fatigue
effect give @a[distance=..18.5] minecraft:instant_health 1 3 true
effect give @a[distance=..18.5] minecraft:saturation 1 4 true
effect give @a[distance=..18.5] minecraft:regeneration 12 2 true
effect give @a[distance=..18.5] minecraft:absorption 12 3 true
effect give @a[distance=..18.5] minecraft:strength 12 2 true
effect give @a[distance=..18.5] minecraft:speed 12 2 true
effect give @a[distance=..18.5] minecraft:resistance 12 2 true
particle minecraft:dust 0.92 0.58 0.32 1.35 ~ ~1.2 ~ 4.6 1.0 4.6 0.08 95
particle minecraft:heart ~ ~1 ~ 3.8 1.2 3.8 0.06 50
particle minecraft:happy_villager ~ ~1 ~ 3.4 1.2 3.4 0.07 38
execute at @s positioned ~6.0 ~0.3 ~0.0 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~4.24 ~0.3 ~4.24 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~0.0 ~0.3 ~6.0 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-4.24 ~0.3 ~4.24 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-6.0 ~0.3 ~0.0 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-4.24 ~0.3 ~-4.24 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-0.0 ~0.3 ~-6.0 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~4.24 ~0.3 ~-4.24 run particle minecraft:dust 0.92 0.58 0.32 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
