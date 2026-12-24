execute if dimension douluo:slaughter_city run tp @s 0.5 40 336 180 0
execute if dimension douluo:slaughter_city run tellraw @s {"text":"已返回入口广场 (0,40,338)。","italic":false,"color":"aqua"}
execute unless dimension douluo:slaughter_city run tellraw @s {"text":"你不在杀戮之都，无法使用该传送。","italic":false,"color":"red"}
