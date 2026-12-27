effect give @s minecraft:slowness 3 1 true
execute at @s if score @s dl_seagod_p matches 0 if entity @e[type=minecraft:marker,tag=dl_sg_t1_cp1,distance=..3.4] run scoreboard players set @s dl_seagod_p 1
execute at @s if score @s dl_seagod_p matches 1 if entity @e[type=minecraft:marker,tag=dl_sg_t1_cp2,distance=..3.4] run scoreboard players set @s dl_seagod_p 2
execute at @s if score @s dl_seagod_p matches 2 if entity @e[type=minecraft:marker,tag=dl_sg_t1_cp3,distance=..3.4] run scoreboard players set @s dl_seagod_p 3
execute at @s if score @s dl_seagod_p matches 3 if entity @e[type=minecraft:marker,tag=dl_sg_t1_cp4,distance=..3.4] run scoreboard players set @s dl_seagod_p 4
execute at @s if score @s dl_seagod_p matches 1..3 run title @s actionbar {"text":"海神之光 · 已过威压门 ","color":"aqua","extra":[{"score":{"name":"@s","objective":"dl_seagod_p"},"color":"yellow"},{"text":" / 4","color":"aqua"}]}
execute if score @s dl_seagod_p matches 4 run title @s actionbar {"text":"穿过最后一道门，登顶海神台！","color":"gold"}
execute at @s if score @s dl_seagod_p matches 4 if entity @e[type=minecraft:marker,tag=dl_sg_t1_top,distance=..3.4] run function douluo:gameplay/seagod/pass
execute if score @s dl_seagod matches 1 if score @s dl_seagod_p matches 1.. if entity @s[y=-24,dy=4] run function douluo:gameplay/seagod/out_of_bounds
