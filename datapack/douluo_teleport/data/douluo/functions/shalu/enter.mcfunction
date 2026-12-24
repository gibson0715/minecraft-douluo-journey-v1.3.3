advancement revoke @s only douluo:shalu/drink_bloody_mary
effect clear @s minecraft:glowing
execute in douluo:slaughter_city run tp @s 0 40 338 180 0
tellraw @s {"text":"你饮下了血腥玛丽，眼前的世界扭曲坍缩——再睁眼，已身处杀戮之都。","color":"dark_red"}
tellraw @s {"text":"前方路口有引路人「血衣」(0,40,334)，正北方地狱杀戮场常驻司仪 (0,40,36)；西侧血月祭坛有归途血门。","color":"gray"}
title @s times 10 70 25
title @s title {"text": "杀 戮 之 都", "color": "dark_red", "bold": true}
title @s subtitle {"text": "饮尽血腥玛丽，踏入罪恶之城", "color": "gray"}
playsound minecraft:entity.wither.spawn master @s ~ ~ ~ 0.45 0.55
playsound minecraft:block.respawn_anchor.charge master @s ~ ~ ~ 0.9 0.6
playsound minecraft:ambient.crimson_forest.mood master @s ~ ~ ~ 0.8 0.6

