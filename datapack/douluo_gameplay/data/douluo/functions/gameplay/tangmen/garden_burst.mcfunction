particle minecraft:explosion ~ ~0.8 ~ 1 0.2 1 0 2
particle minecraft:flame ~ ~0.8 ~ 4 0.4 4 0.15 80
particle minecraft:item_snowball ~ ~0.8 ~ 4 0.4 4 0.15 80
playsound minecraft:entity.generic.explode hostile @a ~ ~ ~ 0.9 1.2
execute as @a[distance=..10] at @s run damage @s 24 minecraft:mob_attack
execute as @a[distance=..10] at @s run effect give @s minecraft:wither 3 0 true

