# 旧存档武魂觉醒石清理：上线检测一次，清掉并补 5 金魂币
execute store result score #stone_tmp dl_tmp run clear @s minecraft:snowball{CustomModelData:2210} 0
execute if score #stone_tmp dl_tmp matches 1.. run scoreboard players add @s dl_gold 5
clear @s minecraft:snowball{CustomModelData:2210} 9999
tag @s add dl_stone_migrated
