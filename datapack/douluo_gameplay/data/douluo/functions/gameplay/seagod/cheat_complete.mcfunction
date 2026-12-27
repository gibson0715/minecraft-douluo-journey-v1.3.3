execute if score @s dl_seagod matches 10.. run return 0
function douluo:gameplay/seagod/reset_attempt
tag @s remove dl_sg_pending
function douluo:gameplay/seagod/ensure_realm
scoreboard players set @s dl_seagod 9
function douluo:gameplay/seagod/pass_9
