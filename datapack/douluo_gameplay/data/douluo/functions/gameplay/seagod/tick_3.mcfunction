effect give @s minecraft:water_breathing 10 0 true
execute at @s unless entity @e[type=minecraft:marker,tag=dl_sg_t3_pillar,distance=..7] run scoreboard players set @s dl_seagod_p 0
execute at @s if entity @e[type=minecraft:marker,tag=dl_sg_t3_pillar,distance=..7] run scoreboard players add @s dl_seagod_t 1
execute at @s if entity @e[type=minecraft:marker,tag=dl_sg_t3_pillar,distance=..7] if score @s dl_seagod_t matches 20.. run scoreboard players set @s dl_seagod_t 0
execute at @s if entity @e[type=minecraft:marker,tag=dl_sg_t3_pillar,distance=..7] if score @s dl_seagod_t matches 0 run scoreboard players add @s dl_seagod_p 1
execute at @s if entity @e[type=minecraft:marker,tag=dl_sg_t3_pillar,distance=..7] run particle minecraft:bubble ~ ~1 ~ 2 1 2 0.05 12
execute if score @s dl_seagod_p matches 10 run damage @s 2 minecraft:magic
execute if score @s dl_seagod_p matches 20 run damage @s 2 minecraft:magic
execute if score @s dl_seagod_p matches 30 run damage @s 2 minecraft:magic
execute if score @s dl_seagod_p matches 40 run damage @s 2 minecraft:magic
execute if score @s dl_seagod_p matches 50 run damage @s 2 minecraft:magic
execute if score @s dl_seagod_p matches 1..59 run title @s actionbar {"text":"潮汐炼体：","color":"aqua","extra":[{"score":{"name":"@s","objective":"dl_seagod_p"},"color":"yellow"},{"text":" / 60 秒","color":"aqua"}]}
execute if score @s dl_seagod_p matches 60.. run function douluo:gameplay/seagod/pass
