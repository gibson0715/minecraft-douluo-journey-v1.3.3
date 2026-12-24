playsound douluo:shalu_ambient master @s ~ ~ ~ 0.9 1.0
title @s title {"text":"杀 戮 之 都","italic":false,"color":"dark_red","bold":true}
title @s subtitle {"text":"没有规则，只有生存","italic":false,"color":"gray"}
title @s times 8 50 15
tellraw @s {"text":"【杀戮之都】PvP 全面开放。累计击杀 100 名对手即可夺得「杀神」称号，并获得挑战杀戮之王·唐晨的资格。","italic":false,"color":"red"}
tag @s add dl_shalu_entered
tellraw @s {"text":"【杀戮之都】入口引路人「血衣」在 (0,40,334)，靠近即可点击对话；地狱杀戮场司仪在 (0,40,36)，可发起竞技场挑战。","italic":false,"color":"gold"}
tellraw @s {"text":"离开杀戮之都：前往西侧归途血门按钮，或输入 /function douluo:shalu/leave 返回小镇。","italic":false,"color":"aqua"}
tellraw @s [{"text":"[打开杀戮之都指引（含快捷传送）]","color":"yellow","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:shalu/help"},"hoverEvent":{"action":"show_text","contents":"查看 NPC 位置、竞技场规则与百胜进度"}}]
