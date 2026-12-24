# v133 地狱路限时与分段推进检测（每秒执行）
# v1.3.3 修复：原条件同时要求存在 dl_hr_boss 且不存在 dl_hr_sN，三关永远无法推进；改为：该段首领不存在即通关
execute as @a[tag=dl_hr_active] run scoreboard players remove @s dl_hr_timer 1
execute as @a[tag=dl_hr_active,scores={dl_hr_timer=..0}] run function douluo:gameplay/shalu/hellroad/fail
execute as @a[tag=dl_hr_active] at @s unless dimension douluo:slaughter_city run function douluo:gameplay/shalu/hellroad/fail
execute in douluo:slaughter_city as @a[tag=dl_hr_active,scores={dl_hr_stage=1}] at @s unless entity @e[type=!minecraft:player,tag=dl_hr_s1] run function douluo:gameplay/shalu/hellroad/stage1_clear
execute in douluo:slaughter_city as @a[tag=dl_hr_active,scores={dl_hr_stage=2}] at @s unless entity @e[type=!minecraft:player,tag=dl_hr_s2] run function douluo:gameplay/shalu/hellroad/stage2_clear
execute in douluo:slaughter_city as @a[tag=dl_hr_active,scores={dl_hr_stage=3}] at @s unless entity @e[type=!minecraft:player,tag=dl_hr_s3] run function douluo:gameplay/shalu/hellroad/stage3_clear
execute as @a[tag=dl_hr_active] at @s run title @s actionbar [{"text":"地狱路剩余时间：","color":"red"},{"score":{"name":"@s","objective":"dl_hr_timer"},"color":"yellow"},{"text":" 秒","color":"red"}]
