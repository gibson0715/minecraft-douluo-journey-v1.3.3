# v1.3.4：神赐魂环 50 秒盘膝承接完成 —— 由模组 SoulRingAbsorbManager 在吸收成功时调用
execute unless score @s dl_god_done matches 1 run return 0
execute if score @s dl_god_ring matches 1 run return 0
scoreboard players set @s dl_god_ring 1
scoreboard players set @s dl_god_skill 1
scoreboard players set @s dl_ring10 6
tag @s remove dl_god_ring_pending
title @s title {"text":"神 赐 魂 环 · 归 位","color":"gold","bold":true,"italic":false}
title @s subtitle {"text":"第十魂环已就位 · 第十魂技解锁 · 神技降世","color":"yellow","bold":true,"italic":false}
title @s times 10 60 20
playsound douluo:true_body master @a ~ ~ ~ 1.05 1.12
playsound douluo:ring_absorb master @a ~ ~ ~ 1.0 1.2
playsound minecraft:ui.toast.challenge_complete master @a ~ ~ ~ 0.9 1.0
particle minecraft:totem_of_undying ~ ~1.2 ~ 1.4 1.6 1.4 0.3 200
particle minecraft:glow ~ ~1.2 ~ 1.8 1.8 1.8 0.22 140
particle minecraft:end_rod ~ ~1.0 ~ 1.2 1.6 1.2 0.12 80
tellraw @s [{"text":"【神赐魂环】","color":"gold","bold":true},{"text":"金色魂环已从头顶融入、常驻脚底！你的第十魂技·神技正式解锁。","color":"yellow"}]
tellraw @s [{"text":"提示：","color":"gray"},{"text":"按数字键 0 或长按 R 呼出魂技轮盘选择第十魂技。","color":"white"}]