execute unless score #hr_loaded dl_tick matches 1 if entity @a[tag=dl_hr_active] run function douluo:gameplay/shalu/hellroad/acquire
# Kill receipts are consumed once before the next checkpoint can be reached.
execute as @a[tag=dl_hr_active] at @s unless dimension douluo:slaughter_city run function douluo:gameplay/shalu/hellroad/fail
execute as @a[tag=dl_hr_active,tag=dl_hr_defeated,scores={dl_hr_stage=1,dl_hr_timer=1..}] at @s if dimension douluo:slaughter_city run function douluo:gameplay/shalu/hellroad/stage1_clear
execute as @a[tag=dl_hr_active,tag=dl_hr_defeated,scores={dl_hr_stage=2,dl_hr_timer=1..}] at @s if dimension douluo:slaughter_city run function douluo:gameplay/shalu/hellroad/stage2_clear
execute as @a[tag=dl_hr_active,tag=dl_hr_defeated,scores={dl_hr_stage=3,dl_hr_timer=1..}] at @s if dimension douluo:slaughter_city run function douluo:gameplay/shalu/hellroad/stage3_clear
execute as @a[tag=dl_hr_active] run scoreboard players remove @s dl_hr_timer 1
execute as @a[tag=dl_hr_active,scores={dl_hr_timer=..0}] at @s run function douluo:gameplay/shalu/hellroad/fail
execute as @a[tag=dl_hr_active] at @s run title @s actionbar [{"text":"地狱路剩余时间：","color":"red"},{"score":{"name":"@s","objective":"dl_hr_timer"},"color":"yellow"},{"text":" 秒","color":"red"}]
execute if score #hr_loaded dl_tick matches 1 in douluo:slaughter_city positioned 0.5 40 -430 if entity @a[tag=dl_hr_active,scores={dl_hr_stage=1},distance=..60000] if loaded ~ ~ ~ run function douluo:gameplay/shalu/hellroad/spawn_stage1
execute if score #hr_loaded dl_tick matches 1 in douluo:slaughter_city positioned 0.5 40 -430 unless entity @a[tag=dl_hr_active,scores={dl_hr_stage=1},distance=..60000] run kill @e[type=!minecraft:player,tag=dl_hr_s1,distance=..256]
execute if score #hr_loaded dl_tick matches 1 in douluo:slaughter_city positioned 0.5 40 -430 unless entity @e[tag=dl_hr_s1,distance=..256] run kill @e[type=minecraft:item_display,tag=dl_hr_s1_model,distance=..256]
execute if score #hr_loaded dl_tick matches 1 in douluo:slaughter_city positioned 0.5 40 -730 if entity @a[tag=dl_hr_active,scores={dl_hr_stage=2},distance=..60000] if loaded ~ ~ ~ run function douluo:gameplay/shalu/hellroad/spawn_stage2
execute if score #hr_loaded dl_tick matches 1 in douluo:slaughter_city positioned 0.5 40 -730 unless entity @a[tag=dl_hr_active,scores={dl_hr_stage=2},distance=..60000] run kill @e[type=!minecraft:player,tag=dl_hr_s2,distance=..256]
execute if score #hr_loaded dl_tick matches 1 in douluo:slaughter_city positioned 0.5 40 -730 unless entity @e[tag=dl_hr_s2,distance=..256] run kill @e[type=minecraft:item_display,tag=dl_hr_s2_model,distance=..256]
execute if score #hr_loaded dl_tick matches 1 in douluo:slaughter_city positioned 0.5 40 -1010 if entity @a[tag=dl_hr_active,scores={dl_hr_stage=3},distance=..60000] if loaded ~ ~ ~ run function douluo:gameplay/shalu/hellroad/spawn_stage3
execute if score #hr_loaded dl_tick matches 1 in douluo:slaughter_city positioned 0.5 40 -1010 unless entity @a[tag=dl_hr_active,scores={dl_hr_stage=3},distance=..60000] run kill @e[type=!minecraft:player,tag=dl_hr_s3,distance=..256]
execute if score #hr_loaded dl_tick matches 1 in douluo:slaughter_city positioned 0.5 40 -1010 unless entity @e[tag=dl_hr_s3,distance=..256] run kill @e[type=minecraft:item_display,tag=dl_hr_s3_model,distance=..256]
execute if score #hr_loaded dl_tick matches 1 unless entity @a[tag=dl_hr_active] run function douluo:gameplay/shalu/hellroad/release
