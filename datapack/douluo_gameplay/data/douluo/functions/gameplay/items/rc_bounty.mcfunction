kill @e[type=minecraft:snowball,distance=..5,sort=nearest,limit=1]
scoreboard players set #has dl_tmp 0
execute if score @s dl_bounty matches 1 run scoreboard players set #has dl_tmp 1
execute if score #has dl_tmp matches 1 run function douluo:gameplay/items/refund/cmd_2221
execute if score #has dl_tmp matches 1 run tellraw @s {"text":"你已经接取了一份悬赏令，完成当前悬赏后再接取新的。","italic":false,"color":"yellow"}
execute if score #has dl_tmp matches 0 run function douluo:gameplay/bounty/accept
