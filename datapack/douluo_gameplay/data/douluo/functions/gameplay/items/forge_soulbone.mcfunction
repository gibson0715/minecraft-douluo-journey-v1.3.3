give @s minecraft:snowball{CustomModelData:2222,display:{Name:'{"text":"魂骨","italic":false,"color":"aqua"}',Lore:['{"text":"右键融入体内：永久获得抗性与力量","italic":false,"color":"gray"}','{"text":"由五枚魂骨碎片在铁匠熔炉中锻造而成","italic":false,"color":"gray"}']}} 1
playsound douluo:ring_absorb master @s ~ ~ ~ 0.9 0.8
particle minecraft:enchant ~ ~1 ~ 0.8 1.0 0.8 0.8 40
tellraw @s {"text":"[[DLN]]五枚魂骨碎片在魂力熔炉中凝聚成一块魂骨！右键即可融入体内。","italic":false,"color":"aqua","bold":true}
