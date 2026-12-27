tag @s remove dl_hr_defeated
tag @s add dl_hr_active
scoreboard players set @s dl_hr_stage 1
scoreboard players set @s dl_hr_timer 420
title @s title {"text":"地 狱 路","color":"dark_red","bold":true}
title @s subtitle {"text":"三段拦路恶灵 · 限时 7 分钟","color":"red"}
title @s times 8 40 12
tellraw @s {"text":"【地狱路】试炼开启！须在 7 分钟内连续击破三段拦路恶灵，方可抵达杀神祭坛。","color":"dark_red","bold":true}
tellraw @s {"text":"第一段·血煞已现身前方桥面（约 0,40,-430）。沿桥一路向北即可遭遇。","color":"gold"}
playsound douluo:shalu_ambient master @s ~ ~ ~ 1.0 0.8
execute unless score #hr_loaded dl_tick matches 1 run function douluo:gameplay/shalu/hellroad/acquire
execute in douluo:slaughter_city positioned 0.5 40 -430 if loaded ~ ~ ~ run function douluo:gameplay/shalu/hellroad/spawn_stage1
