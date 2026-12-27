execute if entity @s[tag=dl_sg_t8_wait] run scoreboard players operation @s dl_seagod_p = @s dl_sg_hits
execute if entity @s[tag=dl_sg_t8_wait] if score @s dl_seagod_p matches ..2 unless entity @e[type=!minecraft:player,tag=dl_sg_lamp_mob,distance=..49] run function douluo:gameplay/seagod/t8_lamps
execute if score @s dl_seagod_p matches 0..2 if entity @e[type=!minecraft:player,tag=dl_sg_lamp_mob,distance=..50] run title @s actionbar {"text":"海神魂灯 · 已点亮 ","color":"aqua","extra":[{"score":{"name":"@s","objective":"dl_seagod_p"},"color":"yellow"},{"text":" / 3","color":"aqua"}]}
execute if entity @s[tag=dl_sg_t8_wait] if score @s dl_seagod_p matches 3.. if score @s dl_rings matches 9.. if score @s dl_bone matches 1.. run function douluo:gameplay/seagod/t8_ready
execute if entity @s[tag=dl_sg_t8_ready] if score @s dl_sg_hits matches 1.. if score @s dl_rings matches 9.. if score @s dl_bone matches 1.. run function douluo:gameplay/seagod/pass
execute if entity @s[tag=dl_sg_t8_ready] unless entity @e[type=!minecraft:player,tag=dl_sg_t8_boss,distance=..49] run function douluo:gameplay/seagod/t8_ready
