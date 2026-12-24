particle minecraft:item_slime ~ ~1 ~ 5 0.8 5 0.08 80
particle minecraft:flame ~ ~1 ~ 4 0.5 4 0.02 30
playsound minecraft:entity.ravager.roar hostile @a ~ ~ ~ 0.9 1.0
execute as @a[distance=..12] at @s run effect give @s minecraft:poison 4 1 true
execute as @a[distance=..16] at @s run effect give @s minecraft:slowness 3 0 true
execute as @a[distance=..14] at @s run damage @s 8 minecraft:magic
