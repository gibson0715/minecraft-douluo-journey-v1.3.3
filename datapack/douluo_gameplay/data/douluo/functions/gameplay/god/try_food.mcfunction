scoreboard players set #f1 dl_tmp 0
scoreboard players set #f2 dl_tmp 0
scoreboard players set #f3 dl_tmp 0
scoreboard players set #f4 dl_tmp 0
scoreboard players set #f5 dl_tmp 0
execute store result score #f1 dl_tmp run clear @s minecraft:bread 0
execute store result score #f2 dl_tmp run clear @s minecraft:cooked_beef 0
execute store result score #f3 dl_tmp run clear @s minecraft:golden_apple 0
execute store result score #f4 dl_tmp run clear @s minecraft:cake 0
execute store result score #f5 dl_tmp run clear @s minecraft:honey_bottle 0
execute if score #f1 dl_tmp matches 1.. if score #f2 dl_tmp matches 1.. if score #f3 dl_tmp matches 1.. if score #f4 dl_tmp matches 1.. if score #f5 dl_tmp matches 1.. run function douluo:gameplay/god/try_food_ok
execute unless score #f1 dl_tmp matches 1.. run tellraw @s {"text":"食神宴尚缺：面包 ×1","italic":false,"color":"yellow"}
execute unless score #f2 dl_tmp matches 1.. run tellraw @s {"text":"食神宴尚缺：熟牛排 ×1","italic":false,"color":"yellow"}
execute unless score #f3 dl_tmp matches 1.. run tellraw @s {"text":"食神宴尚缺：金苹果 ×1","italic":false,"color":"yellow"}
execute unless score #f4 dl_tmp matches 1.. run tellraw @s {"text":"食神宴尚缺：蛋糕 ×1","italic":false,"color":"yellow"}
execute unless score #f5 dl_tmp matches 1.. run tellraw @s {"text":"食神宴尚缺：蜂蜜瓶 ×1","italic":false,"color":"yellow"}
