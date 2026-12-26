execute if entity @e[type=!minecraft:player,tag=dl_sg_t4_boss] run function douluo:gameplay/seagod/t4_hp
execute if entity @s[tag=dl_sg_t4_spawned] unless entity @e[type=!minecraft:player,tag=dl_sg_t4_boss] run function douluo:gameplay/seagod/pass
