execute if score @s dl_seagod matches 7 if score @s dl_seagod_p matches ..2 unless entity @e[type=!minecraft:player,tag=dl_sg_t7_wave] run scoreboard players add @s dl_seagod_p 1
execute if score @s dl_seagod matches 7 if score @s dl_seagod_p matches 1..2 unless entity @e[type=!minecraft:player,tag=dl_sg_t7_wave] if entity @s[scores={dl_seagod_p=1..2}] run function douluo:gameplay/seagod/t7_wave
execute if score @s dl_seagod matches 7 if score @s dl_seagod_p matches 3 run title @s actionbar {"text":"三波威压已破 · 右键祭坛上的海神三叉戟亲手拔起！","color":"gold"}
execute if score @s dl_seagod matches 7 at @s unless entity @e[type=minecraft:item_display,tag=dl_sg_trident_display,distance=..40] run function douluo:gameplay/seagod/t7_display
