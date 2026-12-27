# 玩家主动离开海神领域：保留 dl_seagod 进度，仅清除当前考验的运行标记，重新进入时会从当前考重新开始
tag @s remove dl_sg_t1
tag @s remove dl_sg_t2
tag @s remove dl_sg_t3
tag @s remove dl_sg_t4
tag @s remove dl_sg_t5
tag @s remove dl_sg_t6
tag @s remove dl_sg_t7
tag @s remove dl_sg_t8
tag @s remove dl_sg_t9
scoreboard players set @s dl_seagod_t 0
execute in minecraft:overworld run tp @s -3850 118 232 0 0
tellraw @s {"text":"你已离开海神领域，返回海神岛波塞西处。海神九考进度已保留，再次进入将从当前考重新开始。","italic":false,"color":"aqua"}
# 若海神领域内已无其他玩家，清理残留的考验生物，降低切回主世界后的实体负担
execute in douluo:seagod_realm positioned 0 -16 0 unless entity @a[distance=..60000] run function douluo:gameplay/seagod/cleanup_on_empty