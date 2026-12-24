particle minecraft:crit ~ ~2.2 ~ 2.5 0.8 2.5 0.15 70
particle minecraft:enchanted_hit ~ ~2.2 ~ 2.0 0.6 2.0 0.1 40
playsound minecraft:entity.arrow.shoot hostile @a ~ ~ ~ 1.0 0.75
execute as @a[distance=..22] at @s run damage @s 12 minecraft:mob_attack
execute as @a[distance=..22] at @s run effect give @s minecraft:slowness 2 0 true

