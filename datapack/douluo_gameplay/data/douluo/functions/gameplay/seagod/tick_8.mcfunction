execute if score @s dl_seagod_p matches 0 unless entity @e[type=!minecraft:player,tag=dl_sg_lamp1] run scoreboard players set @s dl_seagod_p 1
execute if score @s dl_seagod_p matches 1 unless entity @e[type=!minecraft:player,tag=dl_sg_lamp2] run scoreboard players set @s dl_seagod_p 2
execute if score @s dl_seagod_p matches 2 unless entity @e[type=!minecraft:player,tag=dl_sg_lamp3] run scoreboard players set @s dl_seagod_p 3
execute if score @s dl_seagod_p matches 0..2 if entity @e[type=!minecraft:player,tag=dl_sg_lamp_mob] run title @s actionbar {"text":"海神魂灯 · 已点亮 ","color":"aqua","extra":[{"score":{"name":"@s","objective":"dl_seagod_p"},"color":"yellow"},{"text":" / 3","color":"aqua"}]}
execute if entity @s[tag=dl_sg_t8_wait] if score @s dl_seagod_p matches 3.. if score @s dl_rings matches 9.. if score @s dl_bone matches 1.. run function douluo:gameplay/seagod/t8_ready
execute if entity @s[tag=dl_sg_t8_ready] unless entity @e[type=!minecraft:player,tag=dl_sg_t8_boss] run function douluo:gameplay/seagod/pass
