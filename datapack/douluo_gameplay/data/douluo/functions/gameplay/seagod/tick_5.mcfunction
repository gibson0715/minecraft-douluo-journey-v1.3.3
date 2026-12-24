execute if score @s dl_seagod matches 5 unless entity @e[type=!minecraft:player,tag=dl_sg_guardian] run scoreboard players add @s dl_seagod_p 1
execute if score @s dl_seagod matches 5 if score @s dl_seagod_p matches 7.. run function douluo:gameplay/seagod/pass
execute if score @s dl_seagod matches 5 unless entity @e[type=!minecraft:player,tag=dl_sg_guardian] if score @s dl_seagod_p matches ..6 run function douluo:gameplay/seagod/t5_spawn
