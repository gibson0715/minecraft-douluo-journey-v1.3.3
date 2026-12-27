scoreboard players set #j1 dl_tmp 0
scoreboard players set #j2 dl_tmp 0
scoreboard players set #j3 dl_tmp 0
scoreboard players set #j4 dl_tmp 0
scoreboard players set #j5 dl_tmp 0
scoreboard players set #j6 dl_tmp 0
scoreboard players set #j7 dl_tmp 0
scoreboard players set #j8 dl_tmp 0
scoreboard players set #j9 dl_tmp 0
execute store result score #j1 dl_tmp run clear @s minecraft:red_dye 0
execute store result score #j2 dl_tmp run clear @s minecraft:orange_dye 0
execute store result score #j3 dl_tmp run clear @s minecraft:yellow_dye 0
execute store result score #j4 dl_tmp run clear @s #douluo:jiucai_green 0
execute store result score #j5 dl_tmp run clear @s minecraft:blue_dye 0
execute store result score #j6 dl_tmp run clear @s minecraft:purple_dye 0
execute store result score #j7 dl_tmp run clear @s minecraft:magenta_dye 0
execute store result score #j8 dl_tmp run clear @s minecraft:cyan_dye 0
execute store result score #j9 dl_tmp run clear @s minecraft:pink_dye 0
execute if score #j1 dl_tmp matches 1.. if score #j2 dl_tmp matches 1.. if score #j3 dl_tmp matches 1.. if score #j4 dl_tmp matches 1.. if score #j5 dl_tmp matches 1.. if score #j6 dl_tmp matches 1.. if score #j7 dl_tmp matches 1.. if score #j8 dl_tmp matches 1.. if score #j9 dl_tmp matches 1.. run function douluo:gameplay/god/try_jiucai_ok
execute unless score #j1 dl_tmp matches 1.. run tellraw @s {"text":"九彩莲台尚缺：红色染料 ×1","italic":false,"color":"yellow"}
execute unless score #j2 dl_tmp matches 1.. run tellraw @s {"text":"九彩莲台尚缺：橙色染料 ×1","italic":false,"color":"yellow"}
execute unless score #j3 dl_tmp matches 1.. run tellraw @s {"text":"九彩莲台尚缺：黄色染料 ×1","italic":false,"color":"yellow"}
execute unless score #j4 dl_tmp matches 1.. run tellraw @s {"text":"九彩莲台尚缺：绿色或黄绿色染料 ×1","italic":false,"color":"yellow"}
execute unless score #j5 dl_tmp matches 1.. run tellraw @s {"text":"九彩莲台尚缺：蓝色染料 ×1","italic":false,"color":"yellow"}
execute unless score #j6 dl_tmp matches 1.. run tellraw @s {"text":"九彩莲台尚缺：紫色染料 ×1","italic":false,"color":"yellow"}
execute unless score #j7 dl_tmp matches 1.. run tellraw @s {"text":"九彩莲台尚缺：品红色染料 ×1","italic":false,"color":"yellow"}
execute unless score #j8 dl_tmp matches 1.. run tellraw @s {"text":"九彩莲台尚缺：青色染料 ×1","italic":false,"color":"yellow"}
execute unless score #j9 dl_tmp matches 1.. run tellraw @s {"text":"九彩莲台尚缺：粉色染料 ×1","italic":false,"color":"yellow"}
