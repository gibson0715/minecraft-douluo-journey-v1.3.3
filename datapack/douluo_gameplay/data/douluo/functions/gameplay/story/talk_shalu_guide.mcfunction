tellraw @s {"text":"===== 血衣 · 杀戮之都入口引路人 =====","italic":false,"color":"gold","bold":true}
tellraw @s {"text":"“新来的？记住三件事：别信任何人、看紧血门、想活命就去地狱杀戮场。”","italic":false,"color":"white"}
tellraw @s {"text":"【生存指南】","italic":false,"color":"yellow","bold":true}
tellraw @s {"text":"1. 入口广场在 (0,40,338)，血衣就在旁边指引，广场可领补给；","italic":false,"color":"gray"}
tellraw @s {"text":"2. 地狱杀戮场在正北方，中心坐标 (0,40,0)，场边常驻「司仪」NPC（0,40,36），与他对话可发起 1v1 竞技场挑战（初级 +1 胜 / 中级 +5 胜 / 高级 +10 胜）；","italic":false,"color":"gray"}
tellraw @s {"text":"3. 黑市摊位在 (-250,40,257)，「黑市老板」与「黑市伙计」常驻门前；黑市伙计可用金魂币购买疗伤药与解毒剂；","italic":false,"color":"gray"}
tellraw @s {"text":"4. 百胜进度：击败司仪安排的对手按档位 +1/+5/+10 胜，里程碑首胜/10/30/50/70/90 胜有奖；30/60/90 胜引来「地狱场主」截杀；累计 100 胜触发「百胜·杀神」。","italic":false,"color":"gray"}
tellraw @s {"text":"5. 北门外地狱路长桥（南端约 0,40,-210）可开启限时 7 分钟的三段 Boss Rush；百胜后前往杀神祭坛（约 0,18,-1250）与唐晨对话，进入独立 Boss 战场挑战杀戮之王。","italic":false,"color":"gray"}
tellraw @s [{"text":"[前往地狱杀戮场] ","color":"red","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/shalu/tp_arena"},"hoverEvent":{"action":"show_text","contents":"传送至地狱杀戮场司仪附近"}},{"text":"[前往黑市] ","color":"gold","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/shalu/tp_market"},"hoverEvent":{"action":"show_text","contents":"传送至黑市摊位 (-249,40,259)"}},{"text":"[返回入口广场]","color":"aqua","clickEvent":{"action":"run_command","value":"/function douluo:gameplay/shalu/tp_plaza"},"hoverEvent":{"action":"show_text","contents":"传送回入口广场"}}]
tellraw @s [{"text":"[查看杀戮之都完整指引]","color":"yellow","clickEvent":{"action":"run_command","value":"/function douluo:shalu/help"},"hoverEvent":{"action":"show_text","contents":"随时可用的杀戮之都帮助"}}]
