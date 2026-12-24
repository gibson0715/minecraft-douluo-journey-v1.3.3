tag @s remove dl_choosing
scoreboard players set @s dl_direction 4
tellraw @s {"text":"你选择了「辅助系」——治疗、增益与团队守护","italic":false,"color":"light_purple","bold":true}
execute store result score #r dl_tmp run time query gametime
scoreboard players operation #r dl_tmp += @s dl_pid
scoreboard players operation #r dl_tmp *= #97 dl_const
scoreboard players operation #r dl_tmp %= #2 dl_const
execute if score #r dl_tmp matches 0 run function douluo:gameplay/awaken/grant_13
execute if score #r dl_tmp matches 1 run function douluo:gameplay/awaken/grant_14
