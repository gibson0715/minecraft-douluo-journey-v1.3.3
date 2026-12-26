tag @s remove dl_god_ready
scoreboard players set #gf1 dl_tmp 0
scoreboard players set #gf2 dl_tmp 0
scoreboard players set #gf3 dl_tmp 0
scoreboard players set #gf4 dl_tmp 0
scoreboard players set #gf5 dl_tmp 0
execute store result score #gf1 dl_tmp run clear @s minecraft:bread 0
execute store result score #gf2 dl_tmp run clear @s minecraft:cooked_beef 0
execute store result score #gf3 dl_tmp run clear @s minecraft:golden_apple 0
execute store result score #gf4 dl_tmp run clear @s minecraft:cake 0
execute store result score #gf5 dl_tmp run clear @s minecraft:honey_bottle 0
execute if score #gf1 dl_tmp matches 1.. if score #gf2 dl_tmp matches 1.. if score #gf3 dl_tmp matches 1.. if score #gf4 dl_tmp matches 1.. if score #gf5 dl_tmp matches 1.. run tag @s add dl_god_ready
