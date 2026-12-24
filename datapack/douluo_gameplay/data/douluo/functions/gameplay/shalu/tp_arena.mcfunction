execute if dimension douluo:slaughter_city run tp @s 0.5 40 42 180 0
execute if dimension douluo:slaughter_city run tellraw @s {"text":"已传送至地狱杀戮场，司仪就在前方（0,40,36），靠近后点击「与司仪对话」即可发起挑战。","italic":false,"color":"yellow"}
execute unless dimension douluo:slaughter_city run tellraw @s {"text":"你不在杀戮之都，无法使用该传送。","italic":false,"color":"red"}
