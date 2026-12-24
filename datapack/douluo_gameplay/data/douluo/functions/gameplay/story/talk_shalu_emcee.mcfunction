tellraw @s {"text":"===== 司仪 · 地狱杀戮场主持 =====","italic":false,"color":"gold","bold":true}
tellraw @s {"text":"“欢迎来到地狱杀戮场！签下生死状，对手随你挑——初、中、高级任选。”","italic":false,"color":"white"}
tellraw @s {"text":"规则：对手会出现在场地中央偏南 (0.5,40,8.5) 并主动攻击你；击败后按档位计入百胜进度：初级 +1 胜、中级 +5 胜、高级 +10 胜，并奖励金魂币。","italic":false,"color":"gray"}
tellraw @s {"text":"同一时间只能进行一场挑战；离开杀戮之都或倒地会被判负。每名对手生命低于 35% 会进入「血怒」（力量 + 速度），务必留好后手。","italic":false,"color":"gray"}
tellraw @s [{"text":"⚔ 初级对手 · 血奴（推荐 Lv.10，400 血 · 7 攻，胜场 +1，5 金魂币）","color":"green","bold":true,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 110"},"hoverEvent":{"action":"show_text","contents":"召唤初级竞技场对手"}}]
tellraw @s [{"text":"⚔ 中级对手 · 血斗士（推荐 Lv.25，1750 血 · 13 攻，胜场 +5，40 金魂币）","color":"yellow","bold":true,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 111"},"hoverEvent":{"action":"show_text","contents":"召唤中级竞技场对手"}}]
tellraw @s [{"text":"⚔ 高级对手 · 血修罗（推荐 Lv.45，4500 血 · 21 攻，胜场 +10，80 金魂币 + 2 魂环结晶）","color":"red","bold":true,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 112"},"hoverEvent":{"action":"show_text","contents":"召唤高级竞技场对手"}}]
tellraw @s [{"text":"[查看我的百胜进度]","color":"aqua","clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 113"},"hoverEvent":{"action":"show_text","contents":"查看当前胜场 / 100 与计分规则"}}]
