execute if dimension douluo:slaughter_city run tp @s -249 40 259 180 0
execute if dimension douluo:slaughter_city run tellraw @s {"text":"已传送至黑市摊位门前 (-249,40,259)，黑市老板 (-250,40,257) 与黑市伙计 (-252,40,257) 就在前方。","italic":false,"color":"gold"}
execute unless dimension douluo:slaughter_city run tellraw @s {"text":"你不在杀戮之都，无法使用该传送。","italic":false,"color":"red"}
