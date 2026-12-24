scoreboard players set @s dl_tm_harvest 600
advancement grant @s only douluo:gameplay/tangmen/harvest
give @s minecraft:snowball{CustomModelData:2330,display:{Name:'{"text":"普通药草","italic":false,"color":"green"}',Lore:['{"text":"冰火两仪眼药园采集的炼药基础材料","italic":false,"color":"gray"}']}} 5
give @s minecraft:snowball{CustomModelData:2335,display:{Name:'{"text":"冰火灵液","italic":false,"color":"aqua"}',Lore:['{"text":"冰火两仪眼凝聚的炼药核心材料","italic":false,"color":"gray"}']}} 1
scoreboard players add @s dl_gold 15
playsound minecraft:block.grass.break master @s ~ ~ ~ 0.9 1.1
particle minecraft:happy_villager ~ ~1 ~ 0.8 0.6 0.8 0.1 20
tellraw @s [{"text":"【药园采集】获得 ","color":"light_purple","italic":false},{"text":"普通药草 ×5、冰火灵液 ×1、金魂币 ×15","color":"aqua"},{"text":"。10 分钟后可再次采集。","color":"gray"}]
