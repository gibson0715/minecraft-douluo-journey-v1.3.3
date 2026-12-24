execute at @s unless entity @e[type=minecraft:marker,tag=dl_sg_t3_pillar,distance=..6] run scoreboard players set @s dl_seagod_p 0
execute at @s if entity @e[type=minecraft:marker,tag=dl_sg_t3_pillar,distance=..6] run scoreboard players add @s dl_seagod_p 1
execute at @s if entity @e[type=minecraft:marker,tag=dl_sg_t3_pillar,distance=..6] run particle minecraft:bubble ~ ~1 ~ 2 1 2 0.05 18
execute if score @s dl_seagod_p matches 1..59 run title @s actionbar {"text":"潮汐炼体：","color":"aqua","extra":[{"score":{"name":"@s","objective":"dl_seagod_p"},"color":"yellow"},{"text":" / 60 秒","color":"aqua"}]}
execute if score @s dl_seagod_p matches 60.. run function douluo:gameplay/seagod/pass
