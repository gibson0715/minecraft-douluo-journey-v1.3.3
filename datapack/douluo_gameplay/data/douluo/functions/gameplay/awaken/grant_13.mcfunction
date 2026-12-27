scoreboard players set @s dl_wuhun 13
scoreboard players set @s dl_awakened 1
execute if score @s dl_power matches ..0 run scoreboard players set @s dl_power 1
advancement grant @s only douluo:gameplay/awakened
give @s minecraft:snowball{CustomModelData:2211,display:{Name:'{"text":"魂师徽章","italic":false,"color":"gold"}',Lore:['{"text":"右键：快速修炼，提升魂力","italic":false,"color":"gray"}','{"text":"按 C：打开魂师面板","italic":false,"color":"gray"}']}} 1
give @s minecraft:snowball{CustomModelData:2214,display:{Name:'{"text":"魂力药剂","italic":false,"color":"aqua"}',Lore:['{"text":"右键饮下：获得 10 点修为（受魂环等级上限限制）","italic":false,"color":"gray"}']}} 2
playsound douluo:ring_absorb master @s ~ ~ ~ 0.8 1.2
particle minecraft:totem_of_undying ~ ~1 ~ 1.5 1.5 1.5 0.2 80
particle minecraft:end_rod ~ ~1 ~ 1 1.5 1 0.1 30
tellraw @s {"text":"◈ 本命武魂：七宝琉璃塔（辅助系）","italic":false,"color":"gold","bold":true}
tellraw @s {"text":"七宝琉璃宗传承武魂，天下第一辅助系武魂。","italic":false,"color":"white"}
tellraw @s {"text":"已发放：魂师徽章、魂力药剂×2。按 ","italic":false,"color":"aqua","extra":[{"keybind":"key.douluoui.wuhun"},{"text":" 一键召唤武魂/开启魂环，按 "},{"keybind":"key.douluoui.panel"},{"text":" 打开魂师面板点击「修炼」即可开始修炼！"}]}
tellraw @s {"text":"【如何开启魂环】前往星斗大森林/猎魂森林/落日森林/极北之地或主世界野外猎杀魂兽，击杀后拾取魂环并右键吸收；每 10 级需吸收一枚新魂环才能继续突破等级上限。","italic":false,"color":"yellow"}
title @s title {"text":"七宝琉璃塔","italic":false,"color":"gold","bold":true}
title @s subtitle {"text":"武魂觉醒 · 辅助系","italic":false,"color":"light_purple"}
title @s times 10 50 15
