execute if score @s dl_god_done matches 1 run return 0
scoreboard players set @s dl_god 1
scoreboard players set @s dl_god_done 1
tag @s add dl_god
tag @s add dl_god_ring_pending
title @s title {"text":"神 位 降 临","color":"gold","bold":true,"italic":false}
title @s subtitle {"text":"神赐魂环即将凝聚 · 盘膝入定承接 50 秒","color":"yellow","bold":true,"italic":false}
title @s times 12 70 24
playsound douluo:true_body master @a ~ ~ ~ 1.0 0.75
playsound minecraft:ui.toast.challenge_complete master @a ~ ~ ~ 0.9 0.8
particle minecraft:totem_of_undying ~ ~1 ~ 1.2 1.6 1.2 0.25 160
particle minecraft:glow ~ ~1 ~ 1.6 1.8 1.6 0.2 120
particle minecraft:end_rod ~ ~1 ~ 1.0 1.4 1.0 0.1 60
tellraw @s [{"text":"【神位传承】","color":"gold","bold":true},{"text":"你继承了神位，全属性 +30% 已生效！金色「神赐魂环」（第十魂环）正在凝聚。","color":"yellow"}]
tellraw @s [{"text":"【承接神赐魂环】","color":"gold","bold":true},{"text":"请找安全处停下——魂环将悬浮于你头顶，你需要盘膝入定 50 秒完成承接。","color":"white"}]
tellraw @s [{"text":"注意：","color":"red"},{"text":"承接期间不可移动、不可攻击，受击会被打断并中断进度（5 秒后自动重新入定）；神赐魂环不会丢失。","color":"gray"}]
tellraw @s [{"text":"承接完成后：第十魂环归位、第十魂技·神技解锁（数字键 0 / 长按 R 滚轮）。","color":"gray"}]