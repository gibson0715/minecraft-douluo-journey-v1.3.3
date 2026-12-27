scoreboard players set @s dl_sg_hits 0
scoreboard players add @s dl_seagod_p 1
execute if score @s dl_seagod_p matches 7.. run function douluo:gameplay/seagod/pass
