tellraw @s {"text":"========== 杀戮之都 · 生存指引 ==========","italic":false,"color":"dark_red","bold":true}
tellraw @s {"text":"【位置】入口广场 (0,40,338)；地狱杀戮场中心 (0,40,0)（中央石雕南侧空地 0.5,40,8.5 为对手登场点）；黑市摊位 (-250,40,257)；杀神祭坛约 (0,18,-1250)。","italic":false,"color":"white"}
tellraw @s {"text":"【入口引路人 · 血衣】(0,40,334)：靠近后点击「与血衣对话」，可看生存指南，并能一键传送到地狱杀戮场 / 黑市 / 入口广场。","italic":false,"color":"gold"}
tellraw @s {"text":"【地狱杀戮场 · 司仪】(0,40,36)：与他对话可查看规则并点击按钮选择初级「血奴」(400 血)、中级「血斗士」(1750 血)、高级「血修罗」(4500 血) 发起 1v1 竞技场挑战。","italic":false,"color":"red"}
tellraw @s {"text":"【胜负计数】击败司仪安排的对手按档位计胜：初级 +1、中级 +5、高级 +10 胜；每名对手生命低于 35% 会进入「血怒」（力量+速度）；在杀戮之都 / 天斗大斗魂场 PvP 击杀玩家各 +1 胜。累计 100 胜自动获得「百胜·杀神」。","italic":false,"color":"yellow"}
tellraw @s {"text":"【黑市】(-250,40,257) 常驻「黑市老板」，旁边的黑市伙计（-252,40,257）可用金魂币购买疗伤药、解毒药与魂骨碎片。","italic":false,"color":"white"}
tellraw @s {"text":"【百胜里程碑】首胜(1) / 10 / 30 / 50 / 70 / 90 胜各有金魂币、魂环结晶与魂骨碎片奖励；30、60、90 胜后会惊动「地狱场主」，下次报名竞技场将遭其截杀（击败 +15 / +20 / +25 胜）。","italic":false,"color":"gold"}
tellraw @s {"text":"【地狱路试炼】地狱杀戮场北门外的地狱路长桥南端（约 0,40,-210）踏上桥面即开启试炼：7 分钟内连续击破「血煞 → 血瞳魔 → 镇路阎将」三段拦路恶灵，通关奖励 150 金魂币、8 魂环结晶、3 魂骨碎片（每位玩家限一次）。","italic":false,"color":"red"}
tellraw @s {"text":"【杀神祭坛】唐晨常驻祭坛 (44,18,-1244)。达成百胜后点击其对话中的「发起挑战」，进入独立 Boss 战场（禁止破坏方块），胜利后自动返回祭坛。","italic":false,"color":"dark_red"}
tellraw @s {"text":"【离开杀戮之都】前往西侧血月祭坛「归途血门」（约 -41,40,320）右键按钮，或直接输入 /function douluo:shalu/leave 返回小镇。","italic":false,"color":"aqua"}
tellraw @s {"text":"【快捷传送（需身处杀戮之都）】","italic":false,"color":"gray"}
tellraw @s [{"text":"[前往地狱杀戮场] ","color":"red","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/shalu/tp_arena"}},{"text":"[前往黑市] ","color":"gold","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/shalu/tp_market"}},{"text":"[返回入口广场]","color":"aqua","clickEvent":{"action":"run_command","value":"/function douluo:gameplay/shalu/tp_plaza"}}]
tellraw @s [{"text":"[查看百胜进度]","color":"yellow","clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 113"}}]
tellraw @s [{"text":"[打开作弊指令大全]","color":"gold","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help_cheats"},"hoverEvent":{"action":"show_text","contents":{"text":"杀戮之都 / 悬赏 / 竞技场作弊指令合集","italic":false,"color":"yellow"}}}]
