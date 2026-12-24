execute if score @s dl_god_done matches 1 run return 0
scoreboard players set @s dl_god 1
scoreboard players set @s dl_god_done 1
scoreboard players set @s dl_god_ring 1
scoreboard players set @s dl_god_skill 1
scoreboard players set @s dl_ring10 6
tag @s add dl_god
title @s title {"text":"神 位 降 临","color":"gold","bold":true,"italic":false}
title @s subtitle {"text":"神赐魂环 · 第十魂技解锁 · 全属性 +30%","color":"yellow","bold":true,"italic":false}
title @s times 12 90 24
playsound douluo:true_body master @a ~ ~ ~ 1.0 0.75
playsound minecraft:ui.toast.challenge_complete master @a ~ ~ ~ 0.9 0.8
particle minecraft:totem_of_undying ~ ~1 ~ 1.2 1.6 1.2 0.25 160
particle minecraft:glow ~ ~1 ~ 1.6 1.8 1.6 0.2 120
particle minecraft:end_rod ~ ~1 ~ 1.0 1.4 1.0 0.1 60
tellraw @s [{"text":"【神位传承】","color":"gold","bold":true},{"text":"你获得了金色「神赐魂环」（第十魂环），第十魂技·神技已解锁！","color":"yellow"}]
tellraw @s [{"text":"神位加成：","color":"gold"},{"text":"生命、攻击、护甲、韧性、移动速度全部 +30%；头顶封号前将显示你的金色神位之名。","color":"white"}]
tellraw @s [{"text":"提示：1~9 魂环只对应 1~9 魂技；第十魂技必须完成神位考验后方可施展（数字键 0 / 长按 R 滚轮）。","color":"gray"}]
tellraw @s [{"text":"一位魂师只能继承一个神位，神位剧情为单线；请谨慎选择你的道路。","color":"gray"}]
