function douluo:gameplay/tangmen/stream/release
scoreboard players add #tm_build dl_tmp 1
execute if score #tm_build dl_tmp matches 120 run function douluo:gameplay/tangmen/stream/finish
