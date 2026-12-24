scoreboard players operation #need dl_tmp = @s dl_bounty_base
scoreboard players operation #need dl_tmp += @s dl_bounty_target
execute if score @s dl_mob_kills >= #need dl_tmp run function douluo:gameplay/bounty/complete
