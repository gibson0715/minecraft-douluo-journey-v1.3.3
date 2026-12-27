tellraw @s {"text":"===== 斗罗大陆 · 作弊指令大全 =====","italic":false,"color":"gold","bold":true}
tellraw @s {"text":"本册收录数据包与模组的全部玩家可用作弊 / 快捷指令，每条都写明作用；点击分类按钮进入子页，子页内每一行都可以直接点击执行对应指令。","italic":false,"color":"white"}
tellraw @s {"text":"使用提示：单人需在创建世界时开启「允许作弊」，联机需 OP 权限；执行命令后界面关闭属正常，按 ","italic":false,"color":"gray","extra":[{"keybind":"key.douluoui.dialog"},{"text":" 可重新打开上一次界面。"}]}
tellraw @s [{"text":"[① 基础开关 · 魂技 · 觉醒/指定武魂]","color":"aqua","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help_cheats/basic"},"hoverEvent":{"action":"show_text","contents":{"text":"武魂开关、释放魂技、补领与 16 武魂直接切换","italic":false,"color":"yellow"}}}]
tellraw @s [{"text":"[② 魂技令牌大全（160 条）]","color":"aqua","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help_cheats/skills"},"hoverEvent":{"action":"show_text","contents":{"text":"16 武魂 × 10 魂技令牌补发，右键可释放对应魂技","italic":false,"color":"yellow"}}}]
tellraw @s [{"text":"[③ 道具 · 魂环 · 魂骨]","color":"aqua","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help_cheats/items"},"hoverEvent":{"action":"show_text","contents":{"text":"货币/药剂/魂环/魂骨补领","italic":false,"color":"yellow"}}}]
tellraw @s [{"text":"[④ Boss 挑战（一）魂兽与武魂殿]","color":"red","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help_cheats/boss1"},"hoverEvent":{"action":"show_text","contents":{"text":"泰坦巨猿 / 天青牛蟒 / 冰碧帝皇蝎 / 深海魔鲸王 / 胡列娜 / 邪月 / 焱","italic":false,"color":"yellow"}}}]
tellraw @s [{"text":"[⑤ Boss 挑战（二）强者与教皇]","color":"red","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help_cheats/boss2"},"hoverEvent":{"action":"show_text","contents":{"text":"古榕 / 唐昊 / 波塞西 / 唐晨 / 唐三 / 比比东 + 战场自救","italic":false,"color":"yellow"}}}]
tellraw @s [{"text":"[⑥ 杀戮之都 · 悬赏 · 里程碑]","color":"dark_red","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help_cheats/shalu"},"hoverEvent":{"action":"show_text","contents":{"text":"竞技场、百胜、玄天功、悬赏、里程碑、探索、PvP","italic":false,"color":"yellow"}}}]
tellraw @s [{"text":"[⑦ 地标传送（42 处）]","color":"green","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help_cheats/tp"},"hoverEvent":{"action":"show_text","contents":{"text":"全部 /function douluo:tp/<地标> 一键传送","italic":false,"color":"yellow"}}}]
tellraw @s [{"text":"[⑧ 等级 · 修为 · 魂环 · 冷却]","color":"light_purple","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help_cheats/level"},"hoverEvent":{"action":"show_text","contents":{"text":"直接改等级/修为/魂力/魂环与清冷却","italic":false,"color":"yellow"}}}]
tellraw @s [{"text":"[⑨ NPC 对话 · 赠礼 · 魂兽 · 系统]","color":"gold","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help_cheats/npc"},"hoverEvent":{"action":"show_text","contents":{"text":"触发 NPC 对话与赠礼、/douluo_beast 魂兽指令、系统维护","italic":false,"color":"yellow"}}}]
tellraw @s [{"text":"[返回玩法说明]","color":"gold","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help"},"hoverEvent":{"action":"show_text","contents":{"text":"打开魂师玩法说明","italic":false,"color":"yellow"}}},{"text":"  [杀戮之都指引]","color":"dark_red","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:shalu/help"},"hoverEvent":{"action":"show_text","contents":{"text":"打开杀戮之都生存指引","italic":false,"color":"yellow"}}}]
# v35_story_begin
tellraw @s [{"text":"[⑩ 主线《蚀魂暗线》· 剧情作弊]","color":"gold","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help_cheats/storyline"},"hoverEvent":{"action":"show_text","contents":{"text":"跳关、模拟击败蚀魂化身、重置主线与进度查看","italic":false}}}]
# v35_story_end
# v36_seagod_help_begin
tellraw @s [{"text":"[⑪ 海神九考 · 神位传承 · 杀神领域]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help_cheats/seagod"},"hoverEvent":{"action":"show_text","contents":{"text":"跳考、直接完成海神九考、清除神考怪物、杀神领域开关","italic":false}}}]
# v36_seagod_help_end
# v130_tangmen_help_begin
tellraw @s [{"text":"[⑫ 唐门工坊 · 魂骨 · 修为 · 秘境（V1.3.0）]","color":"gold","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help_cheats/tangmen"},"hoverEvent":{"action":"show_text","contents":{"text":"唐门剧情一键解锁、双 Boss 跳过、工坊满级、魂骨满配 / 重置、修为直加与秘境传送","italic":false}}}]
# v130_tangmen_help_end
# v1302_shop_hc_begin
tellraw @s [{"text":"[⑬ 金币栏 · 商城 · 魂导器（V1.3.0）]","color":"gold","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help_cheats/shop"},"hoverEvent":{"action":"show_text","contents":{"text":"金币栏加钱 / 清零、打开两个商城、直接获得五档魂导器、传送到商人广场","italic":false}}}]
# v1302_shop_hc_end
