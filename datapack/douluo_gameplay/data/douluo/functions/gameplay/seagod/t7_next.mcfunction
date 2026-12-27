scoreboard players add @s dl_seagod_p 1
scoreboard players set @s dl_sg_hits 0
execute if score @s dl_seagod_p matches 1..2 run function douluo:gameplay/seagod/t7_wave
