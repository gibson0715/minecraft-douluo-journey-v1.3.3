effect give @s minecraft:water_breathing 10 0 true
execute at @s if score @s dl_seagod_p matches 0 if entity @e[type=minecraft:marker,tag=dl_sg_t2_m1,distance=..3] run scoreboard players set @s dl_seagod_p 1
execute at @s if score @s dl_seagod_p matches 1 if entity @e[type=minecraft:marker,tag=dl_sg_t2_m2,distance=..3] run scoreboard players set @s dl_seagod_p 2
execute at @s if score @s dl_seagod_p matches 2 if entity @e[type=minecraft:marker,tag=dl_sg_t2_m3,distance=..3] run scoreboard players set @s dl_seagod_p 3
execute at @s if score @s dl_seagod_p matches 3 if entity @e[type=minecraft:marker,tag=dl_sg_t2_m4,distance=..3] run scoreboard players set @s dl_seagod_p 4
execute if score @s dl_seagod_p matches 0..3 run title @s actionbar {"text":"环形封锁 · 已触碰浮标 ","color":"aqua","extra":[{"score":{"name":"@s","objective":"dl_seagod_p"},"color":"yellow"},{"text":" / 4","color":"aqua"}]}
execute if score @s dl_seagod_p matches 4 run title @s actionbar {"text":"浮标已齐，游回南码头！","color":"gold"}
execute at @s if score @s dl_seagod_p matches 4 if entity @e[type=minecraft:marker,tag=dl_sg_t2_end,distance=..4] run function douluo:gameplay/seagod/pass
execute in douluo:seagod_realm if entity @e[type=minecraft:dolphin,tag=dl_sg_t2_shark,nbt={HurtTime:1s}] run particle minecraft:angry_villager 0 0 0 0 0 0 0 1
