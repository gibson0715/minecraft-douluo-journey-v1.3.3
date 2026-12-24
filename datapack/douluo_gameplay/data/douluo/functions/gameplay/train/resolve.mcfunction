execute if score @s dl_power < @s dl_cap if score @s dl_exp >= @s dl_exp_need run function douluo:gameplay/train/levelup
# v1.3.4 方案2A：到达瓶颈上限后修为最多蓄满当前 1 级，不多存溢出
execute if score @s dl_power >= @s dl_cap if score @s dl_exp > @s dl_exp_need run scoreboard players operation @s dl_exp = @s dl_exp_need
