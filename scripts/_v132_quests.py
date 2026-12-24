# -*- coding: utf-8 -*-
"""V1.3.2 任务书方案 A：序章 / 主线·夜溟卷 / 地区/神位 三轨分章 + 六神位 + 杀戮之都百胜之路 16 任务"""
import os, re, json

CH = r"D:\Users\32088\桌面\mc\work_gameplay\ftbquests\quests\chapters"
ADV = r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\advancements\gameplay"
GODF = r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay\god"


def esc(t):
    return t.replace("\\", "\\\\").replace('"', '\\"')


def qblock(q):
    """q: dict(id,title,icon,x,y,shape,size,deps,desc,tasks,rewards)"""
    L = []
    L.append("\t\t{")
    L.append('\t\t\tid: "%s",' % q["id"])
    L.append('\t\t\ttitle: "%s",' % esc(q["title"]))
    L.append('\t\t\ticon: "%s",' % q["icon"])
    L.append('\t\t\tx: %.1fd,' % q["x"])
    L.append('\t\t\ty: %.1fd,' % q["y"])
    L.append('\t\t\tshape: "%s",' % q.get("shape", "circle"))
    L.append('\t\t\tsize: %.1fd,' % q.get("size", 1.0))
    if q.get("deps"):
        L.append('\t\t\tdependencies: [%s],' % ", ".join('"%s"' % d for d in q["deps"]))
    L.append('\t\t\tdescription: [')
    for i, d in enumerate(q["desc"]):
        L.append('\t\t\t\t"%s"%s' % (esc(d), "," if i < len(q["desc"]) - 1 else ""))
    L.append('\t\t\t],')
    L.append('\t\t\ttasks: [%s],' % ", ".join(q["tasks"]))
    if q.get("rewards"):
        L.append('\t\t\trewards: [%s],' % ", ".join(q["rewards"]))
    L.append('\t\t\t},')
    return "\n".join(L)


def chapter(cid, order, filename, title, icon, quests):
    body = "\n".join(qblock(q) for q in quests)
    return """{
\tid: "%s",
\tgroup: "",
\torder_index: %d,
\tfilename: "%s",
\ttitle: "%s",
\ticon: "%s",
\tquests: [
%s
\t],
\tquest_links: []
}
""" % (cid, order, filename, title, icon, body)


def adv_task(tid, adv):
    return '{ id: "%s", type: "advancement", advancement: "%s", criterion: "" }' % (tid, adv)


def biome_task(tid, biome):
    return '{ id: "%s", type: "biome", biome: "%s" }' % (tid, biome)


def chk_task(tid):
    return '{ id: "%s", type: "checkmark" }' % tid


def exp_reward(rid, amount):
    return '{ id: "%s", type: "command", command: "/function douluo:gameplay/train/qt_exp_%d", elevate_perms: true, silent: true, auto: "disabled" }' % (rid, amount)


def cmd_reward(rid, cmd):
    return '{ id: "%s", type: "command", command: "%s", elevate_perms: true, silent: true, auto: "disabled" }' % (rid, cmd)


def w(path, text):
    open(path, "w", encoding="utf-8", newline="\n").write(text)


# ============================================================
# 1. 序章 · 初入斗罗（仅 10 个新手引导任务）
# ============================================================
prologue = [
    dict(id="2000000000000001", title="初入斗罗大陆", icon="minecraft:writable_book", x=0, y=0, shape="hexagon",
         desc=["你降生在圣魂村，这里是传说开始的地方。",
               "按 L 打开任务书：第一章「序章 · 初入斗罗」只负责带你入门；",
               "主线剧情在「主线 · 夜溟卷」，各大地区、杀戮之都、神位传承与图鉴分列后续章节。"],
         tasks=[adv_task("5000000000000001", "douluo:gameplay/first_join")],
         rewards=[exp_reward("5000000000000003", 30)]),
    dict(id="2000000000000002", title="武魂觉醒", icon="minecraft:nautilus_shell", x=0, y=2, deps=["2000000000000001"],
         desc=["右键使用「武魂觉醒石」，在聊天栏选择武魂方向：强攻 / 敏攻 / 控制 / 辅助 / 食物。",
               "选定方向后，会在该方向武魂池中随机觉醒你的本命武魂，并解锁专属魂技与武魂附体。"],
         tasks=[adv_task("5000000000000004", "douluo:gameplay/awakened")],
         rewards=[exp_reward("5000000000000006", 40)]),
    dict(id="2000000000000003", title="第一次盘膝冥想", icon="minecraft:iron_ingot", x=0, y=4, deps=["2000000000000002"],
         desc=["按 C 打开魂师面板点击「修炼」（或右键魂师徽章）积累修为；修为满后自动提升魂力等级。",
               "魂师面板上方会显示你的总战力与魂力等级，魂力等级决定基础属性、修炼效率与 Boss 挑战门槛。",
               "1~29 级、30~59 级、60~98 级的升级所需修为分段递增；击败史莱克学院唐三可习得玄天功，永久加快修炼速度。"],
         tasks=[adv_task("5000000000000007", "douluo:gameplay/meditate_first")],
         rewards=[exp_reward("5000000000000009", 30)]),
    dict(id="2000000000000004", title="魂士 → 魂师", icon="minecraft:experience_bottle", x=0, y=6, deps=["2000000000000003"],
         desc=["将修为修炼到 10 级，成为真正的魂师。",
               "10 级后等级上限锁死，必须吸收第一枚魂环才能继续提升；之后每 10 级都要吸收下一枚魂环。"],
         tasks=[adv_task("500000000000000A", "douluo:gameplay/level_10")],
         rewards=[exp_reward("500000000000000C", 60)]),
    dict(id="2000000000000005", title="第一魂环", icon="minecraft:paper", x=0, y=8, deps=["2000000000000004"],
         desc=["主世界野外、星斗大森林、猎魂森林与极北之地会自然出现魂兽，击败后掉落对应年份的魂环。",
               "三大森林分为三层：外层百年、中层千年、核心层万年以上；越深入越危险，也越容易遇到高年份魂兽。",
               "魂力达到 10 级后右键魂环吸收，解锁第一魂技；魂环不可越级吸收：前三环最高 9999 年，4~6 环最高 99999 年。"],
         tasks=[adv_task("500000000000000D", "douluo:gameplay/ring_1")],
         rewards=[exp_reward("500000000000000F", 80)]),
    dict(id="2000000000000006", title="武魂附体", icon="minecraft:amethyst_shard", x=0, y=10, deps=["2000000000000005"],
         desc=["按 G 释放武魂附体，武魂模型将浮现并强化自身；再按 G 收回。",
               "潜行 + 右键武魂印记可发动武魂真身（第四魂环解锁）。",
               "吸收第四魂环后等级上限提升到 50 级，40 级起解锁正常飞行。"],
         tasks=[adv_task("5000000000000010", "douluo:gameplay/possess")],
         rewards=[exp_reward("5000000000000012", 50)]),
    dict(id="2000000000000007", title="第一次魂技", icon="minecraft:paper", x=0, y=12, deps=["2000000000000005"],
         desc=["吸收第一魂环后自动解锁第一魂技（无需令牌）。",
               "按数字键 1 释放第一魂技；长按 R 会呼出魂技侧栏（覆盖任务指引），用鼠标滚轮选择后松开释放。",
               "魂技只在主世界野外可破坏地形；城镇、圣魂村、武魂城等区域建筑与 Boss 战场受保护。"],
         tasks=[adv_task("5000000000000013", "douluo:gameplay/skill_first")],
         rewards=[exp_reward("5000000000000015", 60)]),
    dict(id="2000000000000008", title="圣魂村的清晨", icon="minecraft:poppy", x=4, y=2, deps=["2000000000000001"],
         desc=["在圣魂村四处走走，熟悉出生点与风物。",
               "村口有信使·阿七（约 -1819,66,540），村长·老杰克会告诉你主线《夜溟卷》的开端；这里也是每次重生的固定出生点。"],
         tasks=[biome_task("5000000000000016", "douluo:shenghun_village")],
         rewards=[exp_reward("5000000000000018", 20)]),
    dict(id="2000000000000009", title="诺丁城", icon="minecraft:bookshelf", x=4, y=4, deps=["2000000000000008"],
         desc=["诺丁城是大陆南方的初等学院城，从圣魂村向南即可抵达（约 -2085,68,253）。",
               "城中有守夜人·霍安，他认得血信上的暗鳞印记——主线第一幕会用到他。"],
         tasks=[biome_task("5000000000000019", "douluo:nuoding_city")],
         rewards=[exp_reward("500000000000001B", 30)]),
    dict(id="200000000000000A", title="前往索托城", icon="minecraft:compass", x=4, y=14, deps=["2000000000000006"],
         desc=["史莱克学院就在索托城南郊。",
               "带上你的魂环与魂技前往索托城；在史莱克学院可以找到门卫老周与史莱克七怪。"],
         tasks=[biome_task("500000000000001C", "douluo:suotuo_city")],
         rewards=[exp_reward("500000000000001E", 60)]),
]
w(os.path.join(CH, "douluo_main.snbt"), chapter("1000000000000001", 0, "douluo_main", "序章 · 初入斗罗", "minecraft:writable_book", prologue))

# ============================================================
# 2. 主线 · 夜溟卷（15 任务，四幕四列）
# ============================================================
story = [
    # 第一幕 x=-9
    dict(id="2000000000000301", title="第一幕 · 血信", icon="minecraft:paper", x=-9, y=0, shape="hexagon", deps=["2000000000000001"],
         desc=["在圣魂村村口找信使·阿七（约 -1819,66,540）；若找不到，也可到杀戮之都入口小镇的酒馆找老板·血玛丽（1137.5,88,-3006.5）。",
               "接过染血密函：上面浮现诡异的暗鳞纹路，指向诺丁城。"],
         tasks=[adv_task("5000000000000301", "douluo:gameplay/story/s1")]),
    dict(id="2000000000000302", title="第一幕 · 诺丁城的守夜人", icon="minecraft:clock", x=-9, y=2.5, deps=["2000000000000301"],
         desc=["带着染血密函前往诺丁城（约 -2085,68,253），找守夜人·霍安。",
               "霍安会解读密函并交给你一份抄本：可交给史莱克学院门卫老周、寄往武魂城档案库沈墨，或留在自己手中。",
               "这个选择会被记录，并在终章结局评价中产生影响。"],
         tasks=[adv_task("5000000000000302", "douluo:gameplay/story/s2")]),
    dict(id="2000000000000303", title="第一幕 · 星湖异动", icon="minecraft:bowl", x=-9, y=5, deps=["2000000000000302"],
         desc=["暗鳞名单上出现了星斗大森林的名字。前往星斗小镇找采药姑娘·阿萝（约 714,67,-56）打听消息。",
               "阿萝说最近星斗湖夜里总有黑影出没，守林人石伯一直在盯着。"],
         tasks=[adv_task("5000000000000303", "douluo:gameplay/story/s3")]),
    # 第二幕 x=-3
    dict(id="2000000000000304", title="第二幕 · 守林人石伯", icon="minecraft:oak_sapling", x=-3, y=0, deps=["2000000000000303"],
         desc=["前往星斗湖（约 1966,71,424），找守林人·石伯。",
               "石伯认出密函上的印记来自「蚀魂」——一个正在暗中猎取魂兽与魂师的神秘组织。"],
         tasks=[adv_task("5000000000000304", "douluo:gameplay/story/s4")]),
    dict(id="2000000000000305", title="第二幕 · 星斗湖畔营地", icon="minecraft:iron_sword", x=-3, y=2.5, deps=["2000000000000304"],
         desc=["石伯发现湖畔出现了一处蚀魂卫营地。",
               "清剿湖畔的 3 名蚀魂卫，切断他们在星斗大森林的据点。"],
         tasks=[adv_task("5000000000000305", "douluo:gameplay/story/s5")]),
    dict(id="2000000000000306", title="第二幕 · 向石伯复命", icon="minecraft:emerald", x=-3, y=5, deps=["2000000000000305"],
         desc=["清剿完湖畔营地后，回星斗湖向守林人·石伯复命。",
               "石伯从蚀魂卫身上找到了下一处线索：天斗城。"],
         tasks=[adv_task("5000000000000306", "douluo:gameplay/story/s6")]),
    # 第三幕 x=3
    dict(id="2000000000000307", title="第三幕 · 天斗暗潮", icon="minecraft:shield", x=3, y=0, deps=["2000000000000306"],
         desc=["前往天斗城（禁卫统领·秦岳 约 1353,72,-1680）。",
               "城里近来有人失踪，秦岳怀疑与武魂殿内部的某个秘密派系有关。"],
         tasks=[adv_task("5000000000000307", "douluo:gameplay/story/s7")]),
    dict(id="2000000000000308", title="第三幕 · 药庐失窃", icon="minecraft:potion", x=3, y=2.5, deps=["2000000000000307"],
         desc=["前往七宝琉璃宗药庐，找侍女·青禾（约 598,84,-1693）。",
               "药庐失窃的药材清单与蚀魂实验有关；你可以把证据交给天斗皇室秦岳、留给七宝琉璃宗，或当场焚毁。"],
         tasks=[adv_task("5000000000000308", "douluo:gameplay/story/s8")]),
    dict(id="2000000000000309", title="第三幕 · 教皇殿的阴影", icon="minecraft:book", x=3, y=5, deps=["2000000000000308"],
         desc=["带着线索去武魂城，找档案官·沈墨（约 3572,72,1046）。",
               "沈墨查到了教皇殿深处的旧档：蚀魂暗线与武魂殿某位高层有关。"],
         tasks=[adv_task("5000000000000309", "douluo:gameplay/story/s9")]),
    dict(id="2000000000000310", title="第三幕 · 教皇殿老仆", icon="minecraft:black_dye", x=3, y=7.5, deps=["2000000000000309"],
         desc=["进入武魂城教皇殿，找扫地老仆·陈伯（约 3589,101,896）。",
               "陈伯守着教皇殿最隐秘的旧事；与他对话，弄清「蚀魂暗线」真正的目的。"],
         tasks=[adv_task("5000000000000310", "douluo:gameplay/story/s10")]),
    # 第四幕 x=9
    dict(id="2000000000000311", title="第四幕 · 抉择之路", icon="minecraft:nether_star", x=9, y=0, shape="hexagon", deps=["2000000000000310"],
         desc=["真相已明，陈伯让你选择要走的道路：史莱克并肩、武魂殿内应、借杀戮之都、或独行。",
               "这个选择会决定终章的盟友与结局走向（结局①~④）。"],
         tasks=[adv_task("5000000000000311", "douluo:gameplay/story/s11")]),
    dict(id="2000000000000312", title="第四幕 · 猩红之核", icon="minecraft:blaze_powder", x=9, y=2.5, deps=["2000000000000311"],
         desc=["前往杀戮之都黑市（约 -250,40,257），找密探·影七（-244,40,257）。",
               "影七查到蚀魂暗线的核心——蚀魂化身·夜溟，正准备在杀戮之都凝成「腥红之核」。"],
         tasks=[adv_task("5000000000000312", "douluo:gameplay/story/s12")]),
    dict(id="2000000000000313", title="第四幕 · 夜溟之战", icon="minecraft:netherite_sword", x=9, y=5, deps=["2000000000000312"],
         desc=["击败蚀魂化身·夜溟。",
               "夜溟藏身于杀戮之都深处，建议组队并准备好魂骨技与恢复手段；击败后即可终结蚀魂暗线。"],
         tasks=[adv_task("5000000000000313", "douluo:gameplay/story/s13")]),
    dict(id="2000000000000314", title="第四幕 · 魂核归属", icon="minecraft:amethyst_cluster", x=9, y=7.5, deps=["2000000000000313"],
         desc=["击败夜溟后，回杀戮之都黑市与密探·影七对话。",
               "腥红之核的最终归属将决定大陆的未来。"],
         tasks=[adv_task("5000000000000314", "douluo:gameplay/story/s14")]),
    dict(id="2000000000000315", title="尾声 · 破晓之后", icon="minecraft:beacon", x=9, y=10, shape="hexagon", deps=["2000000000000314"],
         desc=["《夜溟卷》主线完结：你的选择已经写下结局①破晓之盟 / ②武魂新序 / ③修罗新王 / ④自由之魂。",
               "主线结束后仍可继续自由探索：挑战十三位 Boss、完成六大神位剧情（神位传承章）、探索唐门秘境与三大森林。"],
         tasks=[adv_task("5000000000000315", "douluo:gameplay/story/s15")]),
]
# 选择新章节 id（未占用）：100000000000000D
w(os.path.join(CH, "douluo_story_ye.snbt"), chapter("100000000000000D", 1, "douluo_story_ye", "主线 · 夜溟卷", "minecraft:book", story))

# ============================================================
# 3. 杀戮之都 · 百胜之路（16 任务）
# ============================================================
def rw_cmd(tid, cmd):
    return cmd_reward(tid, cmd)

shalu = [
    dict(id="2000000000050001", title="杀戮之都·入口小镇", icon="minecraft:wither_skeleton_skull", x=0, y=0, shape="hexagon", deps=["2000000000030009"],
         desc=["主世界北方的血色小镇，酒馆里卖着血腥玛丽。",
               "坐标：1150, 88, -2982。可用 /function douluo:tp/shalu_town 前往。",
               "找酒馆老板用 1 枚金魂币换「血腥玛丽」，在酒馆内喝下即可进入杀戮之都。"],
         tasks=[biome_task("50000000000000CD", "douluo:shalu_town")],
         rewards=[cmd_reward("50000000000000CE", "/function douluo:gameplay/rewards/shalu_town"), exp_reward("50000000000000CF", 150)]),
    dict(id="2000000000050002", title="踏入杀戮之都", icon="minecraft:redstone_block", x=0, y=2, deps=["2000000000050001"],
         desc=["进入独立维度「杀戮之都」，落地坐标约 (0, 40, 338) 的入口广场。",
               "入口广场常驻引路人「血衣」（0,40,334）：靠近后点击聊天栏「与血衣对话」，可听生存指南并一键传送到地狱杀戮场司仪处。",
               "PvP 在此地全面开放；入口广场西侧归途血门按钮可返回小镇，或输入「/function douluo:shalu/leave」立即离开。"],
         tasks=[adv_task("50000000000000D0", "douluo:gameplay/shalu/enter")],
         rewards=[cmd_reward("50000000000000D1", "/function douluo:gameplay/rewards/shalu_enter"), exp_reward("50000000000000D2", 300)]),
    dict(id="2000000000050003", title="血月广场", icon="minecraft:crying_obsidian", x=0, y=4, deps=["2000000000050002"],
         desc=["入口广场（0,40,338）是杀戮之都的第一站，先找引路人「血衣」了解规则。",
               "从广场向北可直抵地狱杀戮场；黑市位于 (-250,40,257)，黑市老板与黑市伙计常驻门前。「/function douluo:shalu/help」可随时查看指引。"],
         tasks=[biome_task("50000000000000D3", "douluo:shalu_plaza")],
         rewards=[cmd_reward("50000000000000D4", "/function douluo:gameplay/rewards/shalu_plaza"), exp_reward("50000000000000D5", 100)]),
    dict(id="2000000000050004", title="地狱杀戮场", icon="minecraft:nether_bricks", x=0, y=6, deps=["2000000000050003"],
         desc=["巨大的圆形地狱杀戮场（中心 0,40,0，内场半径约 48）是杀戮之都的中心。",
               "场边常驻司仪（0,40,36）：靠近点击「与司仪对话」，可选初级「血奴」（400 血·7 攻·胜场 +1）、中级「血斗士」（1750 血·13 攻·胜场 +5）、高级「血修罗」（4500 血·21 攻·胜场 +10）。",
               "报酬：5 / 40 / 80 金魂币（高级额外 2 魂环结晶）。每名对手生命低于 35% 会进入「血怒」（力量 + 速度），务必留好后手。"],
         tasks=[biome_task("50000000000000D6", "douluo:shalu_arena")],
         rewards=[cmd_reward("50000000000000D7", "/function douluo:gameplay/rewards/shalu_arena"), exp_reward("50000000000000D8", 250)]),
    dict(id="2000000000050005", title="杀戮之都·罪城", icon="minecraft:polished_blackstone_bricks", x=0, y=8, deps=["2000000000050004"],
         desc=["罪恶之城，亡命之徒的聚集地。黑市坐落在 (-250,40,257)，可找黑市老板与黑市伙计补给疗伤药、解毒剂与魂骨碎片。",
               "城内 PvP 全面开放，击败其他玩家 +1 胜并计入百胜进度。"],
         tasks=[biome_task("50000000000000D9", "douluo:shalu_city")],
         rewards=[cmd_reward("50000000000000DA", "/function douluo:gameplay/rewards/shalu_city"), exp_reward("50000000000000DB", 150)]),
    dict(id="2000000000050006", title="地狱路 · 三段试炼", icon="minecraft:basalt", x=2, y=4, deps=["2000000000050002"],
         desc=["地狱杀戮场北门外的地狱路长桥，南端桥头（约 0,40,-210）踏上桥面即开启「地狱路试炼」。",
               "限时 7 分钟，连续击破三段拦路恶灵：血煞（0,40,-430，1400 血）→ 血瞳魔（0,40,-730，3000 血）→ 镇路阎将（0,40,-1010，6000 血）。",
               "通关奖励（每位玩家限一次）：150 金魂币、8 魂环结晶、3 魂骨碎片；超时或离场则试炼失败，回桥头可重试。"],
         tasks=[biome_task("50000000000000DC", "douluo:shalu_hellroad")],
         rewards=[cmd_reward("50000000000000DD", "/function douluo:gameplay/rewards/shalu_hellroad"), exp_reward("50000000000000DE", 300)]),
    dict(id="2000000000050007", title="杀神祭坛", icon="minecraft:soul_lantern", x=2, y=6, deps=["2000000000050006"],
         desc=["抵达杀神祭坛（0,18,-1250 附近），此处常驻杀戮之王「唐晨」NPC（44,18,-1244），并设有重返人间的归途血门。",
               "与唐晨对话可查看百胜进度；达成百胜后点击「发起挑战」进入独立 Boss 战场（推荐战力 12500）。"],
         tasks=[biome_task("50000000000000DF", "douluo:shalu_altar")],
         rewards=[cmd_reward("50000000000000E0", "/function douluo:gameplay/rewards/shalu_altar"), exp_reward("50000000000000E1", 300)]),
    dict(id="2000000000050008", title="百胜·杀神", icon="minecraft:nether_star", x=-3, y=6, shape="hexagon", deps=["2000000000050002"],
         desc=["胜场来源：① 地狱杀戮场司仪安排的 1v1 对手（初级 +1 / 中级 +5 / 高级 +10 胜，地狱场主截杀 +15/+20/+25 胜）；② 在杀戮之都 PvP 击败其他玩家 +1 胜；③ 天斗大斗魂场 PvP 击杀 +1 胜。",
               "在地狱杀戮场找司仪（0,40,36）对话可随时查看当前胜场与百胜进度；累计 100 胜自动触发「百胜·杀神」奖励 200 金魂币 + 10 魂环结晶。",
               "达成百胜即刻获得「杀神领域·初阶」：12 格内敌人虚弱 I + 缓慢，自身力量 I + 速度；同时开启挑战杀戮之王·唐晨的资格，唐晨会传音召你前往杀神祭坛。"],
         tasks=[adv_task("50000000000000E2", "douluo:gameplay/shalu/hundred")],
         rewards=[cmd_reward("50000000000000E3", "/function douluo:gameplay/rewards/shalu_hundred"), exp_reward("50000000000000E4", 800)]),
    dict(id="2000000000050009", title="挑战杀戮之王·唐晨", icon="minecraft:netherite_axe", x=-3, y=8, shape="hexagon", deps=["2000000000050008"],
         desc=["前往杀神祭坛与常驻 NPC「唐晨」对话，点击「发起挑战」进入独立 Boss 战场（超平坦、禁止破坏方块；推荐战力 12500）。",
               "唐晨只接受百胜者的挑战；胜利后自动返回祭坛并领取奖励，同时「杀神领域」完全觉醒：范围扩至 16 格，自身力量提升至 II，领域内敌人虚弱 II + 缓慢。"],
         tasks=[adv_task("50000000000000E5", "douluo:gameplay/boss/tang_chen")],
         rewards=[cmd_reward("50000000000000E6", "/function douluo:gameplay/rewards/tangchen"), exp_reward("50000000000000E7", 1500)]),
    dict(id="2000000000050010", title="杀神领域 · 完全觉醒", icon="minecraft:blaze_powder", x=-3, y=10, shape="hexagon", deps=["2000000000050009"],
         desc=["击败杀戮之王·唐晨后自动触发：杀神领域完全觉醒。",
               "觉醒效果：领域范围由 12 格扩展至 16 格，自身力量提升至 II，领域内敌人虚弱 II + 缓慢。",
               "此强化永久生效；魂力 90 级、九环圆满后可回杀神祭坛找唐晨继承「修罗神」神位（详见神位传承章）。"],
         tasks=[adv_task("5000000000000156", "douluo:gameplay/shalu/killing_domain_awaken")],
         rewards=[exp_reward("5000000000000157", 800)]),
    # 6 里程碑 x=4
    dict(id="2000000000050011", title="百胜里程碑 · 首胜", icon="minecraft:gold_ingot", x=4, y=6, deps=["2000000000050004"],
         desc=["在竞技场取得第一场胜利（初级血奴即算 1 胜）。", "自动奖励：20 金魂币 + 2 魂环结晶。"],
         tasks=[adv_task("5000000000000160", "douluo:gameplay/shalu/win_1")],
         rewards=[exp_reward("5000000000000161", 100)]),
    dict(id="2000000000050012", title="百胜里程碑 · 十胜", icon="minecraft:gold_ingot", x=4, y=8, deps=["2000000000050011"],
         desc=["累计 10 胜。", "自动奖励：60 金魂币 + 4 魂环结晶 + 1 魂骨碎片。"],
         tasks=[adv_task("5000000000000162", "douluo:gameplay/shalu/win_10")],
         rewards=[exp_reward("5000000000000163", 150)]),
    dict(id="2000000000050013", title="百胜里程碑 · 三十胜", icon="minecraft:gold_ingot", x=4, y=10, deps=["2000000000050012"],
         desc=["累计 30 胜。", "自动奖励：120 金魂币 + 6 魂环结晶 + 2 魂骨碎片。",
               "30 胜起惊动「地狱场主 · 赤瞳」（8000 血）：下次报名竞技场时他将亲自下场截杀你，击败 +15 胜、150 金 + 6 结晶 + 2 魂骨碎片。"],
         tasks=[adv_task("5000000000000164", "douluo:gameplay/shalu/win_30")],
         rewards=[exp_reward("5000000000000165", 250)]),
    dict(id="2000000000050014", title="百胜里程碑 · 五十胜", icon="minecraft:gold_ingot", x=4, y=12, deps=["2000000000050013"],
         desc=["累计 50 胜。", "自动奖励：180 金魂币 + 8 魂环结晶 + 3 魂骨碎片。"],
         tasks=[adv_task("5000000000000166", "douluo:gameplay/shalu/win_50")],
         rewards=[exp_reward("5000000000000167", 350)]),
    dict(id="2000000000050015", title="百胜里程碑 · 七十胜", icon="minecraft:gold_ingot", x=4, y=14, deps=["2000000000050014"],
         desc=["累计 70 胜。", "自动奖励：260 金魂币 + 12 魂环结晶 + 4 魂骨碎片。"],
         tasks=[adv_task("5000000000000168", "douluo:gameplay/shalu/win_70")],
         rewards=[exp_reward("5000000000000169", 500)]),
    dict(id="2000000000050016", title="百胜里程碑 · 九十胜", icon="minecraft:nether_star", x=4, y=16, shape="hexagon", deps=["2000000000050015"],
         desc=["累计 90 胜。", "自动奖励：360 金魂币 + 16 魂环结晶 + 5 魂骨碎片。",
               "90 胜惊动终焉的「地狱场主 · 阎罗」（45000 血）：下次报名竞技场时亲临截杀，击败 +25 胜、400 金 + 16 结晶 + 6 魂骨碎片；再拿 10 胜即达成百胜·杀神。"],
         tasks=[adv_task("500000000000016A", "douluo:gameplay/shalu/win_90")],
         rewards=[exp_reward("500000000000016B", 800)]),
]
w(os.path.join(CH, "douluo_shalu.snbt"), chapter("1000000000000006", 6, "douluo_shalu", "地区篇 · 杀戮之都", "minecraft:wither_skeleton_skull", shalu))

# ============================================================
# 4. 神位传承 · 六神位（总览 + 海神九考 13 + 五神位各 3）
# ============================================================
# 读取旧海神九考 13 个任务（quest 20000000000A0001..A000B）保留
old_sg = open(os.path.join(CH, "douluo_seagod.snbt"), encoding="utf-8").read()
# 手工重建：保留原 13 任务的 tasks/rewards 行，重排坐标并统一父依赖
old_blocks = {}
for m in re.finditer(r'\n[ \t]*\{\n[ \t]*id: "(20000000000A000[1-9A-B])".*?\n[ \t]*\},?(?=\n)', old_sg, re.S):
    old_blocks[m.group(1)] = m.group(0)
print("old sea god blocks:", len(old_blocks))

sg_meta = [
    ("20000000000A0001", None), ("20000000000A0002", "20000000000A0001"), ("20000000000A0003", "20000000000A0002"),
    ("20000000000A0004", "20000000000A0003"), ("20000000000A0005", "20000000000A0004"), ("20000000000A0006", "20000000000A0005"),
    ("20000000000A0007", "20000000000A0006"), ("20000000000A0008", "20000000000A0007"), ("20000000000A0009", "20000000000A0008"),
    ("20000000000A000A", "20000000000A0009"), ("20000000000A000B", "20000000000A000A"),
]
# 备注：旧海神章只有 11 个任务（接受+踏入+9考）
sgt = []
y = 2.0
for qid, dep in sg_meta:
    blk = old_blocks[qid]
    blk = re.sub(r'([ \t]+)x: -?[0-9.]+d,', r'\1x: 6.0d,', blk, count=1)
    blk = re.sub(r'([ \t]+)y: -?[0-9.]+d,', r'\1y: %.1fd,' % y, blk, count=1)
    y += 2.0
    sgt.append(blk.strip("\n"))

def god_quest(qid, title, icon, x, y, dep, desc, task_id, task_type, adv=None, reward_exp=None, shape="circle", reward_id=None):
    q = dict(id=qid, title=title, icon=icon, x=x, y=y, shape=shape, deps=[dep] if dep else None, desc=desc,
             tasks=[adv_task(task_id, adv)] if task_type == "adv" else [chk_task(task_id)],
             rewards=[exp_reward(reward_id, reward_exp)] if (reward_exp and reward_id) else [])
    return qblock(q).strip("\n")

new_god = []
# 总览
new_god.append(god_quest("20000000000A000F", "神位传承 · 六神位总览", "minecraft:nether_star", 6, 0, None,
    ["斗罗大陆共有六条神位传承线：海神、修罗神、天使神、罗刹神、食神、九彩神女。",
     "一位魂师只能继承一个神位（单线、不可更改）；继承后获得金色「神赐魂环」（第十魂环）与第十魂技·神技，全属性 +30%，头顶封号前会显示金色神位之名（如「海神 · 渐渐斗罗」）。",
     "海神：海神岛找波塞西接受「海神九考」（右列 11 个任务）；修罗神：百胜·杀神领域觉醒 + 击败唐晨后找唐晨；天使神：击败比比东后找千仞雪；罗刹神：击败深海魔鲸王后找比比东；食神：备齐食神宴找奥斯卡；九彩神女：备齐九色染料找宁荣荣。",
     "前置：魂力 90 级、九环圆满（9 枚魂环）。点击下方按钮确认已了解规则。"],
    "500000000000016C", "check", shape="hexagon"))
# 修罗 x=-16
new_god.append(god_quest("20000000000A0010", "修罗神 · 前置：杀神领域觉醒", "minecraft:netherite_axe", -16, 2, "20000000000A000F",
    ["在杀戮之都达成百胜·杀神，并在杀神祭坛击败杀戮之王·唐晨，使杀神领域完全觉醒（详见「地区篇 · 杀戮之都」）。"],
    "500000000000016D", "adv", "douluo:gameplay/shalu/killing_domain_awaken"))
new_god.append(god_quest("20000000000A0011", "继承修罗神位", "minecraft:nether_star", -16, 4, "20000000000A0010",
    ["条件：魂力 90 级 + 九环圆满 + 杀神领域·完全觉醒。",
     "前往杀戮之都·杀神祭坛（约 44,18,-1244）与唐晨对话，点击「继承修罗神位」（单线选择，继承后不可更改）。",
     "继承后获得金色神赐魂环（第十魂环）、第十魂技与全属性 +30%。"],
    "500000000000016E", "adv", "douluo:gameplay/god/asura"))
new_god.append(god_quest("20000000000A0012", "修罗神赐魂环 · 第十魂技", "minecraft:golden_apple", -16, 6, "20000000000A0011",
    ["继承修罗神位后自动获得第十魂环「神赐魂环」（金色）与第十魂技·神技。",
     "按数字键 0 或长按 R 滚轮选择第十魂技；1~9 魂环只对应 1~9 魂技。领取后点击完成。"],
    "500000000000016F", "check"))
# 天使 x=-12
new_god.append(god_quest("20000000000A0013", "天使神 · 前置：击败教皇比比东", "minecraft:feather", -12, 2, "20000000000A000F",
    ["前往武魂城·教皇殿击败教皇比比东（推荐战力 9000）。"],
    "5000000000000170", "adv", "douluo:gameplay/boss/bi_dong"))
new_god.append(god_quest("20000000000A0014", "继承天使神位", "minecraft:nether_star", -12, 4, "20000000000A0013",
    ["条件：魂力 90 级 + 九环圆满 + 已击败比比东。",
     "前往武魂城（千仞雪 约 1332,76,-1788），与她对话并点击「继承天使神位」（单线选择，继承后不可更改）。",
     "继承后获得金色神赐魂环、第十魂技与全属性 +30%。"],
    "5000000000000171", "adv", "douluo:gameplay/god/angel"))
new_god.append(god_quest("20000000000A0015", "天使神赐魂环 · 第十魂技", "minecraft:golden_apple", -12, 6, "20000000000A0014",
    ["继承天使神位后自动获得第十魂环「神赐魂环」（金色）与第十魂技·神技。领取后点击完成。"],
    "5000000000000172", "check"))
# 罗刹 x=-8
new_god.append(god_quest("20000000000A0016", "罗刹神 · 前置：击败深海魔鲸王", "minecraft:heart_of_the_sea", -8, 2, "20000000000A000F",
    ["前往瀚海城港口近海击败深海魔鲸王（推荐战力 15000）。"],
    "5000000000000173", "adv", "douluo:gameplay/boss/deep_sea_whale"))
new_god.append(god_quest("20000000000A0017", "继承罗刹神位", "minecraft:nether_star", -8, 4, "20000000000A0016",
    ["条件：魂力 90 级 + 九环圆满 + 已击败深海魔鲸王。",
     "前往武魂城·武魂殿圣殿（约 3590,72,1041）找比比东，点击「继承罗刹神位」（单线选择，继承后不可更改）。",
     "继承后获得金色神赐魂环、第十魂技与全属性 +30%。"],
    "5000000000000174", "adv", "douluo:gameplay/god/rakshasa"))
new_god.append(god_quest("20000000000A0018", "罗刹神赐魂环 · 第十魂技", "minecraft:golden_apple", -8, 6, "20000000000A0017",
    ["继承罗刹神位后自动获得第十魂环「神赐魂环」（金色）与第十魂技·神技。领取后点击完成。"],
    "5000000000000175", "check"))
# 食神 x=-4
new_god.append(god_quest("20000000000A0019", "食神 · 前置：备齐食神宴", "minecraft:cake", -4, 2, "20000000000A000F",
    ["准备 5 种食材各 1：面包、熟牛排、金苹果、蛋糕、蜂蜜瓶（需魂力 90 级 + 九环圆满）。", "备齐后点击完成，前往史莱克学院找奥斯卡。"],
    "5000000000000176", "check"))
new_god.append(god_quest("20000000000A001A", "继承食神神位", "minecraft:nether_star", -4, 4, "20000000000A0019",
    ["前往史莱克学院（奥斯卡 约 -496,68,661），对话后点击「呈上食神宴」（消耗上述五种食材，单线选择，继承后不可更改）。",
     "继承后获得金色神赐魂环、第十魂技与全属性 +30%。"],
    "5000000000000177", "adv", "douluo:gameplay/god/food"))
new_god.append(god_quest("20000000000A001B", "食神赐魂环 · 第十魂技", "minecraft:golden_apple", -4, 6, "20000000000A001A",
    ["继承食神位后自动获得第十魂环「神赐魂环」（金色）与第十魂技·神技。领取后点击完成。"],
    "5000000000000178", "check"))
# 九彩神女 x=0
new_god.append(god_quest("20000000000A001C", "九彩神女 · 前置：备齐九色染料", "minecraft:magenta_dye", 0, 2, "20000000000A000F",
    ["准备 9 种染料各 1：红、橙、黄、绿（黄绿）、蓝、紫、品红、青、粉（需魂力 90 级 + 九环圆满）。", "备齐后点击完成，前往史莱克学院找宁荣荣。"],
    "5000000000000179", "check"))
new_god.append(god_quest("20000000000A001D", "继承九彩神女神位", "minecraft:nether_star", 0, 4, "20000000000A001C",
    ["前往史莱克学院（宁荣荣 约 -494,68,664），对话后点击「点亮九彩莲台」（消耗九种染料，单线选择，继承后不可更改）。",
     "继承后获得金色神赐魂环、第十魂技与全属性 +30%。"],
    "500000000000017A", "adv", "douluo:gameplay/god/jiucai"))
new_god.append(god_quest("20000000000A001E", "九彩神女赐魂环 · 第十魂技", "minecraft:golden_apple", 0, 6, "20000000000A001D",
    ["继承九彩神女位后自动获得第十魂环「神赐魂环」（金色）与第十魂技·神技。领取后点击完成。"],
    "500000000000017B", "check"))

sg_all = "\n".join(new_god + sgt)
sg_text = """{
\tid: "100000000000000B",
\tgroup: "",
\torder_index: 7,
\tfilename: "douluo_seagod",
\ttitle: "神位传承 · 六神位",
\ticon: "minecraft:nether_star",
\tquests: [
%s
\t],
\tquest_links: []
}
""" % sg_all
w(os.path.join(CH, "douluo_seagod.snbt"), sg_text)

# ============================================================
# 5. 神位成就 advancement json 与父函数发放
# ============================================================
GODS = [("asura", "ascend_asura", "修罗神"), ("angel", "ascend_angel", "天使神"), ("rakshasa", "ascend_rakshasa", "罗刹神"),
        ("food", "ascend_food", "食神"), ("jiucai", "ascend_jiucai", "九彩神女")]
os.makedirs(os.path.join(ADV, "god"), exist_ok=True)
GIDNUM = {"asura": 2, "angel": 3, "rakshasa": 4, "food": 5, "jiucai": 6}
for gid, fn, zh in GODS:
    with open(os.path.join(ADV, "god", gid + ".json"), "w", encoding="utf-8") as f:
        f.write('{"criteria":{"granted":{"trigger":"minecraft:impossible"}}}\n')
    p = os.path.join(GODF, fn + ".mcfunction")
    s = open(p, encoding="utf-8").read()
    n = GIDNUM[gid]
    grant = "execute if score @s dl_god_done matches 0 if score @s dl_god_id matches %d run advancement grant @s only douluo:gameplay/god/%s" % (n, gid)
    fin = "execute if score @s dl_god_done matches 0 if score @s dl_god_id matches %d run function douluo:gameplay/god/finalize" % n
    if grant not in s:
        assert fin in s, fn
        s = s.replace(fin, grant + "\n" + fin)
        open(p, "w", encoding="utf-8", newline="\n").write(s)
print("adv + grants done")

# ============================================================
# 6. 地区章节描述重写（按 quest id 替换 description 块）
# ============================================================
def set_desc(path, pairs):
    s = open(path, encoding="utf-8").read()
    for qid, desc in pairs.items():
        pat = re.compile(r'(id: "%s",.*?description: \[)(.*?)(\],\s*\n\s*tasks:)' % qid, re.S)
        m = pat.search(s)
        if not m:
            print("MISS desc", os.path.basename(path), qid)
            continue
        new = "\n" + ",\n".join('\t\t\t\t"%s"' % esc(d) for d in desc) + "\n\t\t\t"
        s = s[:m.start(2)] + new + s[m.end(2):]
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("desc patched", os.path.basename(path))

set_desc(os.path.join(CH, "douluo_soto.snbt"), {
 "2000000000010001": ["史莱克学院位于索托城南郊（约 -487,68,664），门口有门卫老周守着；「只收怪物，不收普通人。」",
                      "学院内有弗兰德院长与史莱克七怪；可在操场挑战唐三（推荐战力 1500），击败后永久习得玄天功。"],
 "2000000000010002": ["星斗小镇（约 714,67,-56）是猎魂者的落脚点，采药姑娘·阿萝常在镇口。",
                      "镇外的星斗大森林分为三层：外层百年、中层千年、核心层万年以上（中心湖一带）；魂兽约 7 分钟刷新一轮。"],
 "2000000000010003": ["猎魂森林位于地图西侧（中心约 -1252,-232），无需令牌——直接在森林中猎杀魂兽即可。",
                      "击杀魂兽会掉落对应年份的魂环；森林分三层：外层百年、中层千年、核心层万年以上，越深入年份越高。"],
 "2000000000010004": ["魂力达到 20 级，突破为大魂师。",
                      "10 级后必须吸收下一枚魂环才能继续升级；按 C 打开魂师面板可查看魂力、战力与已装备魂环。"],
 "2000000000010005": ["吸收第二魂环，解锁第二魂技。", "百年魂环将为你带来更强的被动魂力；魂环会从头顶落下并依次环绕，开启武魂后常驻显示。"],
 "2000000000010006": ["星斗大森林深处的中心湖（核心层）栖息着泰坦巨猿（1984,75,422，推荐战力 12000）与天青牛蟒（1984,74,442，推荐战力 11500）。",
                      "两位帝皇为 80 级 Boss，可组队挑战：队友越多 Boss 血量按人数倍增，击败后可获十万年魂环与丰厚奖励。"],
 "2000000000010007": ["庚辛城以铸造闻名的铁匠公会坐落于此，这里的炉火昼夜不熄。", "在庚辛城可锻造与强化装备，是打造魂导器的好地方。"],
 "2000000000010008": ["西鲁城是商会云集的贸易之城；城中商人可用金魂币交易各类材料，金魂币余额显示在屏幕金币栏中，不占背包。"],
 "200000000001000A": ["天斗帝国首都位于大陆北方（约 1353,72,-1680）。", "下一地区：天斗城、七宝琉璃宗、星罗城与浩瀚海疆。"],
})

set_desc(os.path.join(CH, "douluo_empires.snbt"), {
 "2000000000020001": ["天斗帝国都城，繁华冠绝大陆（约 1350,72,-1680）；禁卫统领·秦岳常驻于此。"],
 "2000000000020003": ["斗魂场是魂师切磋的舞台。", "此处为大陆少数开放 PvP 的区域之一；在此击败玩家会计入杀戮之都百胜进度。"],
 "2000000000020005": ["唐门驻地，暗器与毒术冠绝天下。",
                      "天斗城工坊街的铁匠协会会长楼高（约 1345,72,-1673）会发布「唐门工坊」委托，带你进入唐门秘境。"],
 "2000000000020006": ["上三宗之一，七宝琉璃塔的宗门（约 598,84,-1695）；古榕（推荐战力 3200）镇守于此，药庐侍女·青禾也在附近。"],
 "2000000000020009": ["冰火两仪眼（药园西门约 -526,70,-1685），仙品药草生长的宝地。",
                      "完成唐门试炼后可找独孤博挑战药园守护兽·冰火毒蛟（推荐战力 3300），胜利后每 10 分钟可采集一轮药草。"],
 "200000000002000A": ["落日森林是魂兽栖息的密林（中心约 -520,-1686），分三层：外层百年、中层千年、核心层万年以上。"],
 "200000000002000B": ["天斗皇室专用的狩猎场（中心约 1120,-1130），魂兽众多，同样分为三层。"],
 "200000000002000C": ["上三宗之首，昊天锤的宗门，隐于群山之巅（约 2934,82,-1896）；唐昊（推荐战力 5000）在此守山。"],
 "200000000002000D": ["昊天宗山脚下的村落，可从这里登山前往昊天宗。"],
 "200000000002000F": ["吸收第三魂环，解锁第三魂技；前三环最高可吸收 9999 年魂环。"],
 "2000000000020012": ["瀚海城是大陆通往无尽海的门户；港口近海盘踞着深海魔鲸王（推荐战力 15000）。"],
})

set_desc(os.path.join(CH, "douluo_far.snbt"), {
 "2000000000030001": ["极北冰原严寒彻骨，冰系魂兽游荡（冰碧帝皇蝎约 2204,92,-3198，推荐战力 11000）。"],
 "2000000000030002": ["魂力达到 40 级，突破为魂宗。", "第四魂环位开启，武魂真身也将在第四环后解锁；40 级起解锁正常飞行。"],
 "2000000000030005": ["无尽海深处的海神岛（约 -3850,118,232），海神的传承之地；大祭司波塞西（推荐战力 7800）常驻海神殿。"],
 "2000000000030006": ["七圣柱守护的海神殿（-3850,118,229），大祭司波塞西长居于此。", "魂力 70 级后可找波塞西接受「海神九考」——详见「神位传承 · 六神位」章节。"],
 "2000000000030007": ["七圣柱之一的海马圣柱，海神九考第 5 考的试炼之地（位于海神领域内）。"],
 "2000000000030009": ["魂力达到 50 级，突破为魂王。", "第五魂环位开启；杀戮之都的大门也向你敞开。"],
 "200000000003000A": ["吸收第五魂环，获得更高阶的魂环被动；第 4~6 环最高可吸收 99999 年魂环。"],
 "200000000003000C": ["武魂城（约 3572,72,1046），天下魂师的圣地。", "下一地区：教皇殿、武魂殿圣殿与封号斗罗之路。"],
})

set_desc(os.path.join(CH, "douluo_wuhun.snbt"), {
 "2000000000040001": ["武魂城（约 3572,72,1046）矗立着教皇殿与武魂殿圣殿；档案官·沈墨与黄金一代胡列娜（推荐战力 900）、邪月（950）、焱（1200）都在城中。"],
 "2000000000040002": ["教皇殿（约 3589,101,896）前，武魂殿的权柄在此彰显；教皇比比东（推荐战力 9000）坐镇于此。"],
 "2000000000040003": ["武魂殿圣殿，天使神像俯瞰众生；比比东（3590,72,1041）在此接受罗刹神位传承。"],
 "2000000000040005": ["吸收第六魂环；第 4~6 环最高可吸收 99999 年魂环。"],
 "2000000000040006": ["魂力达到 70 级，突破为魂圣。", "70 级后可找海神岛波塞西接受海神九考。"],
 "2000000000040007": ["吸收第七魂环；第七环起魂环年份无上限，百万年魂环亦可吸收（如深海魔鲸王）。"],
 "2000000000040008": ["魂力达到 80 级，突破为魂斗罗。", "80 级可挑战星斗大森林的泰坦巨猿与天青牛蟒。"],
 "200000000004000A": ["魂力达到 90 级，受封封号斗罗；头顶会显示你的封号，继承神位后封号前还会加上金色神位之名。"],
})

set_desc(os.path.join(CH, "douluo_tangmen.snbt"), {
 "20000000000C0003": ["从遗址西侧通路前往唐门试炼场（东门进入），与守碑人墨问确认后开始试炼。",
                      "守关 Boss：机关傀「墨问」19500 血、技能伤害 ×1.3，推荐战力 2500（约 40 级以上再挑战）。",
                      "战斗中禁止飞行；试炼场为 60 格高斗兽场式石墙围合。",
                      "奖励：金魂币 ×50 + 魂环结晶 ×2 + 修为 400。"],
 "20000000000C0004": ["过试炼后前往冰火两仪眼药园（西门进），与独孤博对话并挑战药园守护兽。",
                      "守护兽：冰火毒蛟 24650 血、攻击 26.1、技能伤害 ×1.45，推荐战力 3300；药园内战斗同样禁止飞行。",
                      "胜利后药园开放，可每 10 分钟向独孤博采集一轮药草。",
                      "奖励：金魂币 ×80 + 冰火灵液 ×1 + 修为 600。"],
 "20000000000C0005": ["向独孤博点击「采集一轮药草」，获得普通药草、冰火灵液与金魂币。",
                      "按 C 打开魂师面板 → 工坊：锻造千年/万年/十万年魂骨匣、唐门暗器、秘籍与炼药；仙草首次炼化永久生效。",
                      "魂骨碎片（5 枚）右键可融合为随机「魂骨匣」，开启按 40/30/15/10/5% 概率开出百年~百万年魂骨。",
                      "奖励：普通药草 ×3 + 修为 100。"],
})

set_desc(os.path.join(CH, "douluo_relics.snbt"), {
 "2000000000090001": ["斗罗大陆通用货币分为金魂币、银魂币与铜魂币。",
                      "金魂币余额显示在屏幕右上角金币栏，不占背包格子；可通过任务书奖励、击杀魂兽与悬赏获得。"],
 "2000000000090005": ["魂骨碎片产自强大的魂兽与魂师 Boss。",
                      "集齐 5 枚后右键融合为「魂骨匣」，右键开启随机开出百年(40%)/千年(30%)/万年(15%)/十万年(10%)/百万年(5%)魂骨；右键魂骨可融入体内永久获得属性与魂骨技。"],
})

# ============================================================
# 7. 章节 order_index / 标题重排
# ============================================================
META = {
 "douluo_main": (0, "序章 · 初入斗罗"),
 "douluo_story_ye": (1, "主线 · 夜溟卷"),
 "douluo_soto": (2, "地区篇 · 索托城与史莱克"),
 "douluo_empires": (3, "地区篇 · 天斗城与星罗"),
 "douluo_far": (4, "地区篇 · 极北之地与海神岛"),
 "douluo_wuhun": (5, "地区篇 · 武魂城与封号斗罗"),
 "douluo_shalu": (6, "地区篇 · 杀戮之都"),
 "douluo_seagod": (7, "神位传承 · 六神位"),
 "douluo_tangmen": (8, "地区篇 · 唐门工坊"),
 "douluo_bounty": (9, "探索篇 · 悬赏与探索"),
 "douluo_beast_codex": (10, "图鉴 · 魂兽图鉴"),
 "douluo_master_codex": (11, "图鉴 · 魂师图鉴"),
 "douluo_relics": (12, "图鉴 · 斗罗风物"),
}
for fn, (order, title) in META.items():
    p = os.path.join(CH, fn + ".snbt")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r'order_index: \d+,', 'order_index: %d,' % order, s, count=1)
    s = re.sub(r'title: ".*?",', 'title: "%s",' % title, s, count=1)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
print("chapters reordered")

# 校验：ID 唯一
ids = []
for f in os.listdir(CH):
    if f.endswith(".snbt"):
        ids += re.findall(r'id: "([0-9A-F]+)"', open(os.path.join(CH, f), encoding="utf-8").read())
dup = [i for i in set(ids) if ids.count(i) > 1]
print("total ids", len(ids), "dups", dup)