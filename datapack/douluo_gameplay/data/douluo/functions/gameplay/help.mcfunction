tellraw @s {"text":"===== 斗罗大陆 · 魂师玩法 =====","italic":false,"color":"gold","bold":true}
tellraw @s {"text":"① 武魂觉醒：到圣魂村右键「圣魂村·武魂觉醒师」，在弹出的觉醒界面选择方向并转动魂盘，随机获得 16 武魂之一（觉醒石已取消）。","italic":false,"color":"white"}
tellraw @s {"text":"② 修炼魂力：按 ","italic":false,"color":"white","extra":[{"keybind":"key.douluoui.panel"},{"text":" 打开魂师面板点击「修炼」，或"},{"keybind":"key.use"},{"text":"「魂师徽章」冥想；普通每次 +3 修为（冷却 4 秒），习得玄天功后每次 +15 修为（冷却 2 秒）。"}]}
tellraw @s {"text":"③ 三重瓶颈：每 10 级需同时满足「主线进度 + 关键 Boss + 下一魂环」才能突破（10/20/…/90 级共 9 档）；卡级时修为最多蓄满当前 1 级，不再溢出，突破后继续升级。击杀魂兽、挖矿、熔炼等原版经验按 1:1 转为魂师修为。","italic":false,"color":"yellow"}
tellraw @s {"text":"④ 猎取魂环：主世界野外与森林（星斗大森林/猎魂森林/落日森林/皇家狩猎场/冰火两仪眼等）会自然生成带 S 级精模的魂兽；森林中魂兽极多且拥有森林专属品种（人面魔蛛、凤尾鸡冠蛇、紫晶翼狮、暗金恐爪熊、地穴蛛皇、噬魂妖花、黄金鳄王、玄冰蛇皇等），野外只少量生成曼陀罗蛇、幽冥狼、疾风魔狼、大地暴熊、紫雷鹰等常见品种；魂兽大多为中立生物（仅人面魔蛛、冰原冰蝎、暗金恐爪熊、地穴蛛皇、噬魂妖花 5 种天生敌对），被打后才会反击。击杀魂兽可获得经验、魂环与替代原版生物的掉落物。","italic":false,"color":"white"}
tellraw @s {"text":"⑤ 吸收魂环：右键魂环，需魂力≥下一环位×10；每次只吸收 1 枚并占据下一个魂环位；第 1~9 魂环依次解锁第 1~9 魂技；第 10 魂技为「神技」，需先获得神位（海神/修罗神/天使神/罗刹神/食神/九彩神女，单线六选一）并完成神位考验后才会解锁，同时获得金色第十魂环「神赐魂环」与 +30% 全属性。","italic":false,"color":"white"}
tellraw @s {"text":"⑥ 武魂召唤：按 ","italic":false,"color":"white","extra":[{"keybind":"key.douluoui.wuhun"},{"text":" 一键召唤/收回武魂并开启魂环。六翼天使、蓝电霸王龙、邪火凤凰、白虎、蓝银皇、七宝琉璃塔等非器武魂为「变身」：角色获得武魂附体外观（第一人称不会遮挡视野），再按 "},{"keybind":"key.douluoui.wuhun"},{"text":" 收回；昊天锤、七杀剑为「手持武魂」：按 "},{"keybind":"key.douluoui.wuhun"},{"text":" 直接凝于主手，"},{"keybind":"key.attack"},{"text":"近战，再按 "},{"keybind":"key.douluoui.wuhun"},{"text":" 收回原物品。旧的「武魂印记」已取消。"}]}
tellraw @s {"text":"⑦ 魂技：按魂技栏显示的键位直接释放对应魂技（第 10 魂技·神技需完成神位考验后解锁）；也可长按 ","italic":false,"color":"white","extra":[{"keybind":"key.douluoui.wheel"},{"text":" 呼出屏幕左侧 10 格魂技侧边栏，用滚轮上下选择后松开 "},{"keybind":"key.douluoui.wheel"},{"text":" 释放；消耗魂力，魂力不足无法施展。"}]}
tellraw @s {"text":"⑧ 重击、魂技与首领招式会暂时击碎地面。安全区仅有碎石与裂纹，管理员可用 /gamerule douluoSkillTerrain false 关闭。","italic":false,"color":"gray"}
tellraw @s {"text":"⑨ 物品用法：请对空气或地面","italic":false,"color":"yellow","extra":[{"keybind":"key.use"},{"text":"使用物品（不要对着箱子/门等可交互方块）。"}]}
tellraw @s {"text":"⑩ 常用指令：/function douluo:help 地标传送；/function douluo:shalu/help 杀戮之都；/trigger dl_trigger set 14 查看常驻 NPC 列表；/function douluo:tp/xingdou_lake 直达中心湖。","italic":false,"color":"gray"}
tellraw @s [{"text":"[打开魂师面板] ","color":"aqua","bold":true,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 10"},"hoverEvent":{"action":"show_text","contents":"查看境界、魂环与魂技"}},{"text":"[补领任务书] ","color":"gold","clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 11"},"hoverEvent":{"action":"show_text","contents":"补发一本 FTB 任务书"}},{"text":"[觉醒指引]","color":"light_purple","clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 12"},"hoverEvent":{"action":"show_text","contents":"查看新觉醒流程指引（找圣魂村武魂觉醒师）"}}]
tellraw @s {"text":"===== Boss · 悬赏 · 区域势力 =====","italic":false,"color":"gold","bold":true}
tellraw @s {"text":"⑧ Boss 挑战：与各地势力 NPC 对话后点击「发起挑战」即可进入独立 Boss 战场（NPC 会告知推荐魂力、推荐战力与奖励）；Boss 可重复挑战，附近 16 格队友会同进，80 格内参与者各自获得奖励。","italic":false,"color":"white"}
tellraw @s {"text":"⑨ 悬赏：向 NPC 购买「悬赏令」，右键接取击杀悬赏，完成自动发放金魂币与魂环结晶。","italic":false,"color":"white"}
tellraw @s {"text":"⑩ 魂骨：右键魂骨碎片可消耗 5 枚锻造「魂骨」，右键魂骨融入体内永久获得抗性与力量。","italic":false,"color":"white"}
tellraw @s {"text":"⑪ PvP 仅在「天斗大斗魂场」与「杀戮之都」开放，其余区域自动和平；死亡不掉落。","italic":false,"color":"white"}
tellraw @s {"text":"⑫ 史莱克学院（索托城东侧）可找唐三发起挑战；击败唐三后永久习得玄天功，修炼速度加快。","italic":false,"color":"light_purple"}
tellraw @s [{"text":"[查看各地势力 NPC 位置]","color":"aqua","clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 14"},"hoverEvent":{"action":"show_text","contents":"列出所有区域势力 NPC 坐标"}}]
tellraw @s {"text":"===== v13 新增：常驻 NPC · Boss 战场 · 魂兽生态 =====","italic":false,"color":"gold","bold":true}
tellraw @s {"text":"⑬ 常驻剧情 NPC：比比东、唐三、小舞、史莱克七怪、唐昊、波塞西、胡列娜、邪月、焱、千仞雪、独孤博、尘心、古榕、唐晨、泰坦巨猿、天青牛蟒、冰帝、深海魔鲸王均常驻原著地点并带 S 级 3D 模型；靠近 5 格自动弹出对话界面（误关后按 ","italic":false,"color":"white","extra":[{"keybind":"key.douluoui.dialog"},{"text":" 键重新打开）。"}]}
tellraw @s {"text":"⑭ Boss 挑战：与携带 Boss 身份的 NPC 对话后点击「发起挑战」即可进入独立 Boss 战场（超平坦、宽阔、禁止破坏/放置方块，附近 16 格队友可一同参战）；击败后奖励按 80 格范围发放并自动传送回 NPC 处。","italic":false,"color":"white"}
tellraw @s {"text":"⑮ 魂兽生态：魂兽只在主世界野外与森林生成（极北之地不再自然生成魂兽）；森林中生成密度远高于野外并独有珍稀品种，主世界野外只生成常见品种；魂兽均带真实碰撞体积的 S 级 3D 精模并替代原版生物。主世界已不再生成原版生物，原版掉落物改由击杀魂兽获得，击杀魂兽也会获得经验。近处魂兽/Boss 头顶会显示血条，你对它们造成的伤害会飘出伤害数字；你的攻击可以把魂兽击退（Boss 也会被小幅击退）。","italic":false,"color":"white"}
tellraw @s {"text":"⑯ 中心湖帝皇：泰坦巨猿与天青牛蟒常驻星斗大森林中心湖，本体模型高约 21 格；靠近 22 格内即可对话/挑战。","italic":false,"color":"gold"}
tellraw @s {"text":"⑯ 魂环与等级：每 10 级必须吸收下一魂环才能突破上限；升级经验（修为）逐级抬高。玄天功：每次修炼修为 +15、冷却 2 秒。","italic":false,"color":"white"}
tellraw @s {"text":"===== 作弊 · 快捷指令 =====","italic":false,"color":"gold","bold":true}
tellraw @s {"text":"⑰ 作弊指令大全：全部数据包 /function douluo:... 与 /trigger dl_trigger 作弊 / 快捷指令已整理成可点击的 UI 手册，每条都注明作用（基础开关、160 条魂技令牌、道具与魂骨、13 位 Boss、杀戮之都、42 处传送、等级修为、NPC 与魂兽指令）。","italic":false,"color":"white"}
tellraw @s [{"text":"[打开作弊指令大全]","color":"gold","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help_cheats"},"hoverEvent":{"action":"show_text","contents":{"text":"按分类查看并一键执行全部作弊 / 快捷指令","italic":false,"color":"yellow"}}}]
# v35_story_begin
tellraw @s {"text":"===== v35 新增：剧情 NPC · 主线《蚀魂暗线》· 金魂币酒馆 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"⑱ 新增 15 位常驻剧情 NPC（酒馆老板血玛丽、老杰克、阿七、霍安、柳三变、老周、阿萝、石伯、秦岳、青禾、沈墨、陈伯、海月、白霜、影七）：靠近 5 格自动弹出可点击对话界面；每人都有随主线阶段变化的台词与指引。","color":"white","bold":false,"italic":false}
tellraw @s {"text":"⑲ 五章主线《蚀魂暗线》：在圣魂村找老杰克（或酒馆找血玛丽）开启；包含 2 次永久路线选择、4 条终章道路与 4 个结局，结局奖励只能领取一次。随时点击下方按钮查看进度与下一步目标。","color":"white","bold":false,"italic":false}
tellraw @s {"text":"⑳ 酒馆兑换调整：血腥玛丽改为 1 枚金魂币兑换（不再是金锭）；与酒馆老板·血玛丽对话点击按钮即可兑换，不依赖原版村民交易。","color":"yellow","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线《蚀魂暗线》进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看当前章节、已做选择与下一步目标","italic":false}}}]
tellraw @s [{"text":"[打开主线作弊指令]","color":"red","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help_cheats/storyline"},"hoverEvent":{"action":"show_text","contents":{"text":"跳关、模拟击败 Boss、重置主线与查看进度","italic":false}}}]
# v35_story_end
# v36_seagod_help_begin
tellraw @s {"text":"===== v36 新增：海神九考 · 杀神领域 · 魂兽等级分层 =====","color":"aqua","bold":true,"italic":false}
tellraw @s {"text":"㉑ 海神九考：魂力达到 70 级后，与海神岛的波塞西（-3850,118,232）对话接受海神九考；进入全新独立维度「海神领域」，依次完成：海神之光 → 环形封锁 → 潮汐炼体 → 巅峰鲨鲸之战 → 挑战圣柱守护者 → 坚持一炷香 → 拔出海神三叉戟 → 九环·全魂骨·复活陪伴者 → 七情考验与神位传承。九考圆满继承海神神位，获海神之心、海神神装、全部魂环年限 +50,000 年与永久海神祝福。","color":"aqua","italic":false,"bold":false}
tellraw @s {"text":"㉒ 杀神领域：杀戮之都达成百胜即获得杀神领域（身边 12 格敌人持续虚弱+缓慢，自身力量+速度）；击败杀戮之王·唐晨后进化为觉醒杀神领域（自身力量 II，领域扩至 16 格并附虚弱 II）。","color":"dark_red","italic":false,"bold":false}
tellraw @s {"text":"㉓ 魂兽等级分层：野外只生成低阶魂兽（物种 1~2 阶），魂兽森林外层只生成低中阶魂兽（物种 1~3 阶），两者年份均千年封顶（<10,000 年）；只有魂兽森林核心区（星斗大森林中心湖及核心林海、冰火两仪眼、猎魂森林/落日森林/皇家狩猎场中心圈）才会生成万年以上（10,000~99,000 年）的高阶魂兽。整体魂兽密度已大幅降低（野外 96 格约 12 只、外层约 24 只、核心约 30 只）。","color":"light_purple","italic":false,"bold":false}
tellraw @s [{"text":"[打开海神九考作弊指令]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help_cheats/seagod"},"hoverEvent":{"action":"show_text","contents":{"text":"跳考、直接完成海神九考、杀神领域开关","italic":false}}}]
# v36_seagod_help_end
# v130_tangmen_help_begin
tellraw @s {"text":"===== V1.3.0 新增：唐门工坊 · 魂骨体系 · 修为经验化 · 战力平衡与竞技场 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"㉔ 经验即修为：击杀生物、挖矿、熔炼等获得的原版经验按 1:1 转为魂师修为；击杀魂兽按「年份 × 0.01」结算（如 5000 年 = 50 修为，最低 1，封顶 500）；挑战 Boss 奖励 1000~5000 修为（按难度阶梯）；FTB 任务书奖励也统一转为修为。修为溢出保留，突破魂环后自动继续使用。","color":"white","bold":false,"italic":false}
tellraw @s {"text":"㉕ 唐门工坊支线：天斗城工坊街找铁匠协会会长·楼高（1345,72,-1673）接委托，用「唐门·秘境令」","color":"aqua","bold":false,"italic":false,"extra":[{"keybind":"key.use"},{"text":"进入唐门秘境；在遗址正门找守碑人·墨问接受唐门试炼（机关傀·墨问 19500 血），通过后前往冰火两仪眼药园找毒斗罗·独孤博，击败药园守护兽·冰火毒蛟（24650 血）开放药园——药草每 10 分钟可采一轮（普通药草 ×5、冰火灵液 ×1、金魂币 ×15）。"}]}
tellraw @s {"text":"㉖ 工坊与魂骨：按 ","color":"white","bold":false,"italic":false,"extra":[{"keybind":"key.douluoui.panel"},{"text":" 打开魂师面板 →「工坊」可锻造 / 炼药（各 Lv.1~10，可双修）：锻造魂骨匣、唐门暗器（袖箭匣、诸葛神弩箭匣、暴雨梨花针、佛怒唐莲、秘境令）与绝学（玄玉手、控鹤擒龙），炼药（冰火灵液、疗伤药、魂力药剂、解毒剂、冰火玉露丸、九转还魂丹）；点击「魂骨」查看并吸收六部位魂骨（头 / 躯干 / 左右臂 / 左右腿 × 百年 / 千年 / 万年 / 十万年 × 九属性），右键魂骨匣抽取，右键魂骨吸收（高品质可替换低品质并返还旧骨），长按 "},{"keybind":"key.douluoui.soulbone"},{"text":" 呼出魂骨技侧栏，滚轮选择部位后松开释放魂骨技。"}]}
tellraw @s {"text":"㉗ 魂兽挑战 · 80 级泰坦巨猿、82 级天青牛蟒、86 级冰帝、90 级深海魔鲸王。双兽各十万年，冰帝完成融合达四十万年，魔鲸王百万年。","color":"yellow","bold":false,"italic":false}
tellraw @s {"text":"㉘ Boss 战场升级：全部 Boss 场地加建 60 格高的史诗竞技场式围墙（常规 Boss 战场为半径 75 格圆形斗兽场，唐门试炼场与药园为 60 格高环形石墙）；Boss 场地 / 维度内禁止飞行（40 级解锁的飞行暂封），战斗结束或离开后自动恢复。","color":"yellow","bold":false,"italic":false}
tellraw @s [{"text":"[打开唐门 · 魂骨 · 修为作弊指令]","color":"gold","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help_cheats/tangmen"},"hoverEvent":{"action":"show_text","contents":{"text":"唐门剧情一键解锁、双 Boss 跳过、工坊满级、魂骨满配 / 重置、修为直加与秘境传送","italic":false}}}]
tellraw @s [{"text":"[打开作弊指令大全]","color":"gold","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help_cheats"},"hoverEvent":{"action":"show_text","contents":{"text":"按分类查看并一键执行全部作弊 / 快捷指令","italic":false}}}]
# v130_tangmen_help_end
# v1302_shop_help_begin
tellraw @s {"text":"===== V1.3.0 新增：金币栏 · 商人与商城 · 魂导器 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"㉙ 金币栏：金魂币不再占背包格子！余额显示在屏幕右上角「金魂币」栏；击杀 / 采集 / 任务奖励的金魂币直接入账，旧存档里遗留的金魂币物品会被自动折算进金币栏。工坊制作与商城购买都从金币栏扣款。","color":"white","bold":false,"italic":false}
tellraw @s {"text":"㉚ 商人 NPC 与商城：圣魂村常驻两位商人——万宝商会掌柜·钱通（材料商，位于老杰克附近）与魂导器阁主·墨衡（魂导器商）。走近点击对话按钮后点「打开商城」，商城界面左侧选商品、右侧选数量（-10/-1/+1/+10/+64/最大/重置）并显示合计与余额不足提示。旧版各城村民商人（悬赏令、药剂等）右键点击也会自动打开同一商城的「旧城兑换」页。","color":"aqua","bold":false,"italic":false}
tellraw @s {"text":"㉛ 魂导器：人物背包界面（","color":"white","bold":false,"italic":false,"extra":[{"keybind":"key.inventory"},{"text":"）左侧新增专属魂导器槽位，只能安装 1 个。空间存储型魂导器共 5 档：明月囊 +20 格（1000 金魂币）、乾坤袋 +40 格（1800）、百宝锦囊 +60 格（2800）、瀚海乾坤囊 +80 格（3800）、二十四桥明月夜 +100 格（5000）。左键槽位：空槽安装 / 已安装则打开存储空间（支持整理、分页）；右键槽位卸下。空间内物品死亡不掉落。"}]}
tellraw @s [{"text":"[打开商城 · 金币栏 · 魂导器作弊指令]","color":"gold","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help_cheats/shop"},"hoverEvent":{"action":"show_text","contents":{"text":"查看并一键执行金币栏、商城、魂导器相关作弊 / 快捷指令","italic":false}}}]
# v1302_shop_help_end
tellraw @s {"text":"第七魂环吸收完成后，施放第七魂技可开启 15 秒武魂真身，冷却 60 秒。","color":"gold","extra":[{"keybind":"key.douluoui.wuhun"},{"text":" 只控制附体或武器。"}]}
