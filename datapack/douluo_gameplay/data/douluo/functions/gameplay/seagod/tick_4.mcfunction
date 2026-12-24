execute if score @s dl_seagod matches 4 if entity @e[type=!minecraft:player,tag=dl_sg_t4_boss,nbt={Health:..4200.0f}] unless entity @e[type=!minecraft:player,tag=dl_sg_t4_p2] run function douluo:gameplay/seagod/t4_phase2
execute if score @s dl_seagod matches 4 if entity @e[type=!minecraft:player,tag=dl_sg_t4_boss,nbt={Health:..1800.0f}] unless entity @e[type=!minecraft:player,tag=dl_sg_t4_p3] run function douluo:gameplay/seagod/t4_phase3
execute if entity @s[tag=dl_sg_t4_spawned] unless entity @e[type=!minecraft:player,tag=dl_sg_t4_boss] run function douluo:gameplay/seagod/pass
