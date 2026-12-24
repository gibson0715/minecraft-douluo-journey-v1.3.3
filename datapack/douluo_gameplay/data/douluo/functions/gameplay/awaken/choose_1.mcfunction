tag @s remove dl_choosing
scoreboard players set @s dl_direction 1
tellraw @s {"text":"你选择了「强攻系」——正面攻坚、爆发伤害与压制","italic":false,"color":"red","bold":true}
execute store result score #r dl_tmp run time query gametime
scoreboard players operation #r dl_tmp += @s dl_pid
scoreboard players operation #r dl_tmp *= #97 dl_const
scoreboard players operation #r dl_tmp %= #6 dl_const
execute if score #r dl_tmp matches 0 run function douluo:gameplay/awaken/grant_1
execute if score #r dl_tmp matches 1 run function douluo:gameplay/awaken/grant_2
execute if score #r dl_tmp matches 2 run function douluo:gameplay/awaken/grant_3
execute if score #r dl_tmp matches 3 run function douluo:gameplay/awaken/grant_5
execute if score #r dl_tmp matches 4 run function douluo:gameplay/awaken/grant_6
execute if score #r dl_tmp matches 5 run function douluo:gameplay/awaken/grant_10
