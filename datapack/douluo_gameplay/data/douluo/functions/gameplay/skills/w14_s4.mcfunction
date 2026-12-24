title @s actionbar {"text":"◆ 九心海棠真身","color":"light_purple","bold":true}
function douluo:gameplay/skills/vfx_ult
playsound douluo:skill_support player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.65 1.15
effect clear @a[distance=..20.3] minecraft:poison
effect clear @a[distance=..20.3] minecraft:wither
effect clear @a[distance=..20.3] minecraft:slowness
effect clear @a[distance=..20.3] minecraft:weakness
effect clear @a[distance=..20.3] minecraft:blindness
effect clear @a[distance=..20.3] minecraft:nausea
effect clear @a[distance=..20.3] minecraft:hunger
effect clear @a[distance=..20.3] minecraft:levitation
effect clear @a[distance=..20.3] minecraft:mining_fatigue
effect give @a[distance=..20.3] minecraft:instant_health 1 2 true
effect give @a[distance=..20.3] minecraft:regeneration 12 2 true
effect give @a[distance=..20.3] minecraft:resistance 12 2 true
effect give @a[distance=..20.3] minecraft:absorption 14 4 true
effect give @a[distance=..20.3] minecraft:health_boost 12 3 true
particle minecraft:dust 1.00 0.52 0.68 1.35 ~ ~1.2 ~ 4.8 1.1 4.8 0.08 105
particle minecraft:heart ~ ~1 ~ 4 1.4 4 0.08 55
particle minecraft:totem_of_undying ~ ~1 ~ 3.6 1.4 3.6 0.1 36
execute at @s positioned ~6.2 ~0.3 ~0.0 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~5.02 ~0.3 ~3.64 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~1.92 ~0.3 ~5.9 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-1.92 ~0.3 ~5.9 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-5.02 ~0.3 ~3.64 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-6.2 ~0.3 ~0.0 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-5.02 ~0.3 ~-3.64 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-1.92 ~0.3 ~-5.9 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~1.92 ~0.3 ~-5.9 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~5.02 ~0.3 ~-3.64 run particle minecraft:dust 1.00 0.52 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
