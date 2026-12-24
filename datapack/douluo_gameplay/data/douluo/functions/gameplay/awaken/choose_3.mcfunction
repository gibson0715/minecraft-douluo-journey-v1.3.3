tag @s remove dl_choosing
scoreboard players set @s dl_direction 3
tellraw @s {"text":"你选择了「控制系」——束缚、削弱与掌控战场","italic":false,"color":"green","bold":true}
execute store result score #r dl_tmp run time query gametime
scoreboard players operation #r dl_tmp += @s dl_pid
scoreboard players operation #r dl_tmp *= #97 dl_const
scoreboard players operation #r dl_tmp %= #3 dl_const
execute if score #r dl_tmp matches 0 run function douluo:gameplay/awaken/grant_7
execute if score #r dl_tmp matches 1 run function douluo:gameplay/awaken/grant_8
execute if score #r dl_tmp matches 2 run function douluo:gameplay/awaken/grant_11
