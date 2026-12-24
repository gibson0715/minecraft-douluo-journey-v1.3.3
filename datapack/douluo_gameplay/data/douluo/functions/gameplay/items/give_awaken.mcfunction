execute if score @s dl_awakened matches 1 run tellraw @s {"text":"你已经觉醒武魂。","italic":false,"color":"red"}
execute unless score @s dl_awakened matches 1 run give @s minecraft:snowball{CustomModelData:2210,display:{Name:'{"text":"武魂觉醒石","italic":false,"color":"aqua"}',Lore:['{"text":"右键使用：选择武魂方向后随机觉醒","italic":false,"color":"gray"}','{"text":"出生地：圣魂村","italic":false,"color":"gray"}']}} 1
