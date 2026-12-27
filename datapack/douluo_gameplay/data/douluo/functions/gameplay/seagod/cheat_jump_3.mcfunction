function douluo:gameplay/seagod/reset_attempt
tag @s remove dl_sg_pending
function douluo:gameplay/seagod/ensure_realm
scoreboard players set @s dl_seagod 3
scoreboard players set @s dl_seagod_affinity 10
scoreboard players set @s dl_seagod_p 0
scoreboard players set @s dl_seagod_t 0
tellraw @s {"text":"已跳转到海神九考·第 3 考（海神亲和力 10%）。","color":"gold","italic":false}
function douluo:gameplay/seagod/enter
