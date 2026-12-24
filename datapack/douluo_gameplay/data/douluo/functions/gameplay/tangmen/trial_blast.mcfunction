particle minecraft:explosion_emitter ~ ~0.5 ~ 0.4 0.2 0.4 0 1
particle minecraft:crit ~ ~1 ~ 3 0.4 3 0.2 80
playsound minecraft:entity.generic.explode hostile @a ~ ~ ~ 1.0 0.8
execute as @a[distance=..7] at @s run damage @s 24 minecraft:mob_attack
execute as @a[distance=..9] at @s run effect give @s minecraft:slowness 4 1 true
execute as @a[distance=..9] at @s run effect give @s minecraft:weakness 4 0 true

