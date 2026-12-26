scoreboard players set @s dl_god_trial_p 3
playsound minecraft:block.amethyst_block.chime master @s ~ ~ ~ 1 0.98
particle minecraft:end_rod ~ ~1 ~ 0.5 0.8 0.5 0.02 16
execute if score @s dl_god_trial_p matches 1..8 run title @s actionbar {"text":"九彩莲瓣已点亮 3 / 9","color":"light_purple","bold":true}
execute if score @s dl_god_trial_p matches 9.. run function douluo:gameplay/god/pass_jiucai
