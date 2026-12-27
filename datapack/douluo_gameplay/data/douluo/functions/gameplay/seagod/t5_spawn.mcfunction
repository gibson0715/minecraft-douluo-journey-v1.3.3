function douluo:gameplay/seagod/open_round
kill @e[type=!minecraft:player,tag=dl_sg_guardian,distance=..50]
execute if score @s dl_seagod_p matches 0 run function douluo:gameplay/seagod/t5_spawn_0
execute if score @s dl_seagod_p matches 1 run function douluo:gameplay/seagod/t5_spawn_1
execute if score @s dl_seagod_p matches 2 run function douluo:gameplay/seagod/t5_spawn_2
execute if score @s dl_seagod_p matches 3 run function douluo:gameplay/seagod/t5_spawn_3
execute if score @s dl_seagod_p matches 4 run function douluo:gameplay/seagod/t5_spawn_4
execute if score @s dl_seagod_p matches 5 run function douluo:gameplay/seagod/t5_spawn_5
execute if score @s dl_seagod_p matches 6 run function douluo:gameplay/seagod/t5_spawn_6
function douluo:gameplay/seagod/bind_round
