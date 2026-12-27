execute unless entity @s[tag=dl_sg_active] run function douluo:gameplay/seagod/claim
execute unless entity @s[tag=dl_sg_active] run return 0
execute unless entity @s[tag=dl_sg_fresh] run function douluo:gameplay/seagod/advance
tag @s remove dl_sg_fresh
