# 3A：区域云的视觉与判定分离（每 20 tick 由 second_tick 调用一次）。
execute as @e[type=minecraft:area_effect_cloud,tag=dl_cl] at @s run function douluo:gameplay/skills/cloud_3a_apply
