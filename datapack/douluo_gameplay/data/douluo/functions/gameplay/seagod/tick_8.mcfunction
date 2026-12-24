execute if entity @s[tag=dl_sg_t8_wait] if score @s dl_rings matches 9.. if score @s dl_bone matches 1.. run function douluo:gameplay/seagod/t8_ready
execute if entity @s[tag=dl_sg_t8_ready] unless entity @e[type=!minecraft:player,tag=dl_sg_t8_boss] run function douluo:gameplay/seagod/pass
