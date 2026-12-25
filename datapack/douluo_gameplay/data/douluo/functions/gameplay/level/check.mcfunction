function douluo:gameplay/train/refresh
scoreboard players operation #old_realm dl_tmp = @s dl_realm
scoreboard players operation @s dl_realm = @s dl_power
scoreboard players operation @s dl_realm /= #10 dl_const
execute if score @s dl_realm > #old_realm dl_tmp run function douluo:gameplay/level/realm_up
execute if score @s dl_power matches 10.. run advancement grant @s only douluo:gameplay/level_10
execute if score @s dl_power matches 20.. run advancement grant @s only douluo:gameplay/level_20
execute if score @s dl_power matches 30.. run advancement grant @s only douluo:gameplay/level_30
execute if score @s dl_power matches 40.. run advancement grant @s only douluo:gameplay/level_40
execute if score @s dl_power matches 50.. run advancement grant @s only douluo:gameplay/level_50
execute if score @s dl_power matches 60.. run advancement grant @s only douluo:gameplay/level_60
execute if score @s dl_power matches 70.. run advancement grant @s only douluo:gameplay/level_70
execute if score @s dl_power matches 80.. run advancement grant @s only douluo:gameplay/level_80
execute if score @s dl_power matches 90.. run advancement grant @s only douluo:gameplay/level_90
execute if score @s dl_power matches 99.. run advancement grant @s only douluo:gameplay/level_99
execute if score @s dl_power matches 100.. run advancement grant @s only douluo:gameplay/level_100
