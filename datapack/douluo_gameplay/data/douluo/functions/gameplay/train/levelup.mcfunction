scoreboard players add @s dl_power 1
scoreboard players operation @s dl_exp -= @s dl_exp_need
function douluo:gameplay/level/check
execute if score @s dl_power < @s dl_cap if score @s dl_exp >= @s dl_exp_need run function douluo:gameplay/train/levelup
