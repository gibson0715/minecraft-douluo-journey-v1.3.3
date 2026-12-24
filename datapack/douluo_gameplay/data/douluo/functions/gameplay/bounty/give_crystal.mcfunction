give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的珍贵材料","italic":false,"color":"gray"}']}} 1
scoreboard players remove #c dl_tmp 1
execute if score #c dl_tmp matches 1.. run function douluo:gameplay/bounty/give_crystal
