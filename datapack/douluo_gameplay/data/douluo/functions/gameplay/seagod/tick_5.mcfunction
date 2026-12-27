execute if score @s dl_sg_hits matches 1.. run function douluo:gameplay/seagod/t5_next
execute unless score @s dl_seagod matches 5 run return 0
execute unless entity @e[type=!minecraft:player,tag=dl_sg_guardian,distance=..49] run function douluo:gameplay/seagod/t5_spawn
execute if score @s dl_seagod matches 5 if score @s dl_seagod_p matches 1..6 run title @s actionbar {"text":"七圣柱守护者 · 已击败 ","color":"aqua","extra":[{"score":{"name":"@s","objective":"dl_seagod_p"},"color":"yellow"},{"text":" / 7","color":"aqua"}]}
