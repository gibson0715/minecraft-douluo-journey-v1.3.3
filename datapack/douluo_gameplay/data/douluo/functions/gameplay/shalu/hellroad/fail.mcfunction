tag @s remove dl_hr_active
tag @s add dl_hr_need_leave
scoreboard players set @s dl_hr_stage 0
scoreboard players set @s dl_hr_timer 0
execute in douluo:slaughter_city run kill @e[type=!minecraft:player,tag=dl_hr_boss]
execute in douluo:slaughter_city run kill @e[type=minecraft:item_display,tag=dl_hr_model]
title @s subtitle {"text":"试炼失败——时限已尽或离场","color":"red"}
tellraw @s {"text":"【地狱路】试炼失败：时限耗尽或中途离场。返回地狱路南端桥头重新踏上桥面即可再次挑战。","color":"red"}
# v132：卸载地狱路三处临时强加载区块
execute in douluo:slaughter_city run forceload remove 0 -430 0 -430
execute in douluo:slaughter_city run forceload remove 0 -730 0 -730
execute in douluo:slaughter_city run forceload remove 0 -1010 0 -1010
