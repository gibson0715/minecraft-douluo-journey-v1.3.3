scoreboard players set @s dl_god_id 1
tag @s add dl_god
tag @s add dl_god_seagod
execute if score @s dl_god_done matches 0 run function douluo:gameplay/god/finalize
