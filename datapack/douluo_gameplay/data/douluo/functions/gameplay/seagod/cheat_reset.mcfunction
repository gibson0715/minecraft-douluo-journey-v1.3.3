function douluo:gameplay/seagod/reset_attempt
tag @s remove dl_sg_pending
function douluo:gameplay/seagod/ensure_realm
tag @s remove dl_god
tag @s remove dl_god_seagod
tag @s remove dl_sg_complete
scoreboard players set @s dl_seagod 0
scoreboard players set @s dl_seagod_affinity 0
scoreboard players set @s dl_seagod_p 0
scoreboard players set @s dl_seagod_t 0
scoreboard players set @s dl_god 0
tellraw @s {"text":"已重置海神九考进度与神位状态。","color":"gold","italic":false}
