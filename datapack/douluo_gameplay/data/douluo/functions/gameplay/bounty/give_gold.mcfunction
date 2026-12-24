scoreboard players add @s dl_gold 1
scoreboard players remove #g dl_tmp 1
execute if score #g dl_tmp matches 1.. run function douluo:gameplay/bounty/give_gold
