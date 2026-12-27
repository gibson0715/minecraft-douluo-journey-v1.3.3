# BossBattle owns phase transitions, telegraphs and damage.
execute if score @s dl_sg_hits matches 1.. run function douluo:gameplay/seagod/pass
execute if score @s dl_seagod matches 4 unless entity @e[type=!minecraft:player,tag=dl_sg_t4_boss,distance=..49] run function douluo:gameplay/seagod/reset_attempt
