function douluo:gameplay/seagod/t7_display
execute if score @s dl_seagod_p matches 0 if score @s dl_sg_hits matches 2 run function douluo:gameplay/seagod/t7_next
execute if score @s dl_seagod_p matches 1..2 if score @s dl_sg_hits matches 3 run function douluo:gameplay/seagod/t7_next
execute if score @s dl_seagod_p matches 0..2 unless entity @e[type=!minecraft:player,tag=dl_sg_t7_wave,distance=..49] run function douluo:gameplay/seagod/t7_wave
execute if score @s dl_seagod matches 7 if score @s dl_seagod_p matches 3 run title @s actionbar {"text":"三波威压已破 · 右键祭坛上的海神三叉戟亲手拔起！","color":"gold"}
