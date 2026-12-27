kill @e[type=!minecraft:player,tag=dl_sg_t7_wave,distance=..49]
function douluo:gameplay/seagod/open_round
execute if score @s dl_seagod_p matches 0 run function douluo:gameplay/seagod/t7_wave_0
execute if score @s dl_seagod_p matches 1 run function douluo:gameplay/seagod/t7_wave_1
execute if score @s dl_seagod_p matches 2 run function douluo:gameplay/seagod/t7_wave_2
function douluo:gameplay/seagod/bind_round
