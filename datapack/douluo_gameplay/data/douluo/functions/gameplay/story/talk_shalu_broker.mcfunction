tellraw @s {"text":"===== 黑市老板 · 杀戮之都黑市 =====","italic":false,"color":"gold","bold":true}
tellraw @s {"text":"“嘿嘿，只要金魂币够，疗伤药、解毒剂、魂骨碎片，我这儿都有。”","italic":false,"color":"white"}
tellraw @s {"text":"黑市伙计就在旁边（-252,40,257），右键他即可用金魂币交易疗伤药、解毒药与魂骨碎片。","italic":false,"color":"gray"}
tellraw @s {"text":"黑市坐标：(-250,40,257)，就在黑市摊位门前。从这里沿主街可返回入口广场或前往地狱杀戮场。","italic":false,"color":"gray"}
tellraw @s [{"text":"[返回入口广场] ","color":"aqua","clickEvent":{"action":"run_command","value":"/function douluo:gameplay/shalu/tp_plaza"},"hoverEvent":{"action":"show_text","contents":"传送回入口广场"}},{"text":"[查看杀戮之都完整指引]","color":"yellow","clickEvent":{"action":"run_command","value":"/function douluo:shalu/help"},"hoverEvent":{"action":"show_text","contents":"随时可用的杀戮之都帮助"}}]
