scoreboard players operation #need dl_tmp = @s dl_rings
scoreboard players operation #need dl_tmp *= #10 dl_const
execute if score @s dl_power < #need dl_tmp run function douluo:gameplay/player/fix_illegal_rings_do
