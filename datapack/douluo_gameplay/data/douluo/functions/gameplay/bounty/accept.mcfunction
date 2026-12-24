execute unless score @s dl_awakened matches 1 run function douluo:gameplay/items/refund/cmd_2221
execute unless score @s dl_awakened matches 1 run tellraw @s {"text":"你尚未觉醒武魂，无法接取悬赏。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 run scoreboard players operation #r dl_tmp = #tick dl_tick
execute if score @s dl_awakened matches 1 run scoreboard players operation #r dl_tmp += @s dl_pid
execute if score @s dl_awakened matches 1 run scoreboard players operation #r dl_tmp += #tick dl_tick
execute if score @s dl_awakened matches 1 run scoreboard players operation #r dl_tmp %= #3 dl_const
execute if score @s dl_awakened matches 1 if score #r dl_tmp matches 0 run function douluo:gameplay/bounty/tier_0
execute if score @s dl_awakened matches 1 if score #r dl_tmp matches 1 run function douluo:gameplay/bounty/tier_1
execute if score @s dl_awakened matches 1 if score #r dl_tmp matches 2 run function douluo:gameplay/bounty/tier_2
