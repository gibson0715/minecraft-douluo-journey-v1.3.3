function douluo:gameplay/seagod/ensure_realm
tag @s remove dl_sg_t1
tag @s remove dl_sg_t2
tag @s remove dl_sg_t3
tag @s remove dl_sg_t4
tag @s remove dl_sg_t5
tag @s remove dl_sg_t6
tag @s remove dl_sg_t7
tag @s remove dl_sg_t8
tag @s remove dl_sg_t9
tag @s remove dl_sg_t8_wait
tag @s remove dl_sg_t8_ready
tag @s remove dl_sg_t8_spawned
tag @s remove dl_sg_t4_spawned
tag @s remove dl_sg_t8_ready
tag @s remove dl_god
tag @s remove dl_god_seagod
tag @s remove dl_sg_complete
scoreboard players set @s dl_seagod 0
scoreboard players set @s dl_seagod_affinity 0
scoreboard players set @s dl_seagod_p 0
scoreboard players set @s dl_seagod_t 0
scoreboard players set @s dl_god 0
function douluo:gameplay/seagod/cheat_clear_mobs
tellraw @s {"text":"已重置海神九考进度与神位状态。","color":"gold","italic":false}
