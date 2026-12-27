effect give @s minecraft:instant_health 1 2
effect clear @s minecraft:poison
effect clear @s minecraft:wither
effect give @s minecraft:regeneration 4 0 true
tellraw @s {"text":"[[DLN]]饮下疗伤药：生命快速恢复，毒素被清除。","italic":false,"color":"red"}
