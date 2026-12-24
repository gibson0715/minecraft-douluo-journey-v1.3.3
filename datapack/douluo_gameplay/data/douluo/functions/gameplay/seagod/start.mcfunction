execute if score @s dl_awakened matches 0 run tellraw @s {"text":"你尚未觉醒武魂，无法接受海神九考。","color":"red","italic":false}
execute if score @s dl_awakened matches 1 if score @s dl_power matches ..69 run tellraw @s {"text":"海神九考是海神神位传承的试炼，需魂力达到 70 级后才能承受。","color":"red","italic":false}
execute if score @s dl_seagod matches 1.. run tellraw @s {"text":"海神九考已经开启，波塞西为你指明领域入口。","color":"aqua","italic":false}
execute if score @s dl_seagod matches 1.. run function douluo:gameplay/seagod/enter
execute if score @s dl_awakened matches 1 if score @s dl_power matches 70.. if score @s dl_seagod matches 0 run function douluo:gameplay/seagod/start_ok
