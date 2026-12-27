tag @s remove dl_hr_defeated
tag @s remove dl_hr_active
tag @s add dl_hr_need_leave
scoreboard players set @s dl_hr_stage 0
scoreboard players set @s dl_hr_timer 0
title @s subtitle {"text":"试炼失败——时限已尽或离场","color":"red"}
tellraw @s {"text":"【地狱路】试炼失败：时限耗尽或中途离场。返回地狱路南端桥头重新踏上桥面即可再次挑战。","color":"red"}
