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
scoreboard players set @s dl_seagod 9
scoreboard players set @s dl_seagod_affinity 115
scoreboard players set @s dl_seagod_p 0
scoreboard players set @s dl_seagod_t 0
function douluo:gameplay/seagod/cheat_clear_mobs
tellraw @s {"text":"已跳转到海神九考·第 9 考（海神亲和力 115%）。","color":"gold","italic":false}
function douluo:gameplay/seagod/enter
