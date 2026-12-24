advancement revoke @s only douluo:shalu/drink_bloody_mary
tag @s remove shalu_in_tavern
execute as @s at @s if dimension minecraft:overworld positioned 1150 90 -3002 if entity @s[distance=..28] run tag @s add shalu_in_tavern
execute if entity @s[tag=shalu_in_tavern] run function douluo:shalu/enter
execute unless entity @s[tag=shalu_in_tavern] run function douluo:shalu/drink_fail
tag @s remove shalu_in_tavern
