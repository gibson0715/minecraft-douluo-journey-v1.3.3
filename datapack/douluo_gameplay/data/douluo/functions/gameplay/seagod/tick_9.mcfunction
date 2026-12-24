execute at @s if score @s dl_seagod_p matches 0 if entity @e[type=minecraft:marker,tag=dl_sg_t9_g1,distance=..3.2] run function douluo:gameplay/seagod/t9_gate_1
execute at @s if score @s dl_seagod_p matches 1 if entity @e[type=minecraft:marker,tag=dl_sg_t9_g2,distance=..3.2] run function douluo:gameplay/seagod/t9_gate_2
execute at @s if score @s dl_seagod_p matches 2 if entity @e[type=minecraft:marker,tag=dl_sg_t9_g3,distance=..3.2] run function douluo:gameplay/seagod/t9_gate_3
execute at @s if score @s dl_seagod_p matches 3 if entity @e[type=minecraft:marker,tag=dl_sg_t9_g4,distance=..3.2] run function douluo:gameplay/seagod/t9_gate_4
execute at @s if score @s dl_seagod_p matches 4 if entity @e[type=minecraft:marker,tag=dl_sg_t9_g5,distance=..3.2] run function douluo:gameplay/seagod/t9_gate_5
execute at @s if score @s dl_seagod_p matches 5 if entity @e[type=minecraft:marker,tag=dl_sg_t9_g6,distance=..3.2] run function douluo:gameplay/seagod/t9_gate_6
execute at @s if score @s dl_seagod_p matches 6 if entity @e[type=minecraft:marker,tag=dl_sg_t9_g7,distance=..3.2] run function douluo:gameplay/seagod/t9_gate_7
execute if score @s dl_seagod_p matches 0..6 run title @s actionbar {"text":"七情心门 · 已过 ","color":"aqua","extra":[{"score":{"name":"@s","objective":"dl_seagod_p"},"color":"yellow"},{"text":" / 7","color":"aqua"}]}
execute if score @s dl_seagod_p matches 7.. run function douluo:gameplay/seagod/pass
