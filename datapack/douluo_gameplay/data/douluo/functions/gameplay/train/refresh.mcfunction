scoreboard players operation @s dl_cap = @s dl_rings
scoreboard players add @s dl_cap 1
scoreboard players operation @s dl_cap *= #10 dl_const
execute if score @s dl_cap matches 100.. run scoreboard players set @s dl_cap 99
execute if score @s dl_plot_cap matches ..0 run scoreboard players set @s dl_plot_cap 10
execute if score @s dl_plot_cap matches 1.. if score @s dl_plot_cap < @s dl_cap run scoreboard players operation @s dl_cap = @s dl_plot_cap
scoreboard players operation @s dl_exp_need = @s dl_power
scoreboard players operation #tier dl_tmp = @s dl_power
scoreboard players operation #tier dl_tmp /= #10 dl_const
scoreboard players operation #tier dl_tmp *= #8 dl_const
scoreboard players operation @s dl_exp_need += #tier dl_tmp
scoreboard players add @s dl_exp_need 5
execute if score @s dl_power matches ..29 run scoreboard players operation @s dl_exp_need *= #4 dl_const
execute if score @s dl_power matches 30..59 run scoreboard players operation @s dl_exp_need *= #6 dl_const
execute if score @s dl_power matches 60.. run scoreboard players operation @s dl_exp_need *= #8 dl_const
scoreboard players set @s dl_exp_cfg 412
