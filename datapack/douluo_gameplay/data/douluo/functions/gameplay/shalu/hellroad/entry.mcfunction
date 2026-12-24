# v132 地狱路试炼入口：踏上地狱路南端桥头（桥南端 x -12..12, y 26..50, z -260..-200）即触发
# 失败后须先离开触发区再重新踏入，避免站在原地被每秒重复拉入试炼
execute as @a[tag=dl_hr_need_leave] unless entity @s[x=-12,y=26,z=-260,dx=24,dy=24,dz=60] run tag @s remove dl_hr_need_leave
execute in douluo:slaughter_city as @a[tag=!dl_hr_active,tag=!dl_hellroad_clear,tag=!dl_hr_need_leave,x=-12,y=26,z=-260,dx=24,dy=24,dz=60] run function douluo:gameplay/shalu/hellroad/start
