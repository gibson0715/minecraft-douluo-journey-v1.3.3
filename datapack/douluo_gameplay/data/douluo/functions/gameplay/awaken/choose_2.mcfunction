tag @s remove dl_choosing
scoreboard players set @s dl_direction 2
tellraw @s {"text":"你选择了「敏攻系」——高速突进、灵活走位与追击","italic":false,"color":"aqua","bold":true}
execute store result score #r dl_tmp run time query gametime
scoreboard players operation #r dl_tmp += @s dl_pid
scoreboard players operation #r dl_tmp *= #97 dl_const
scoreboard players operation #r dl_tmp %= #4 dl_const
execute if score #r dl_tmp matches 0 run function douluo:gameplay/awaken/grant_4
execute if score #r dl_tmp matches 1 run function douluo:gameplay/awaken/grant_9
execute if score #r dl_tmp matches 2 run function douluo:gameplay/awaken/grant_12
execute if score #r dl_tmp matches 3 run function douluo:gameplay/awaken/grant_16
