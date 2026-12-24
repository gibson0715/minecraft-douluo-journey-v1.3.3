execute if score @s dl_god_done matches 1 run tellraw @s {"text":"你已继承神位，一位魂师只能拥有一个神位。","italic":false,"color":"red"}
execute if score @s dl_god_id matches 1.. run tellraw @s {"text":"你已继承神位，一位魂师只能拥有一个神位。","italic":false,"color":"red"}
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 0 run scoreboard players set @s dl_god_id 6
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 6 run tag @s add dl_god_jiucai
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 6 run tellraw @s {"text":"九彩莲台绽放——你继承了「九彩神女」神位！","italic":false,"color":"gold","bold":true}
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 6 run advancement grant @s only douluo:gameplay/god/jiucai
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 6 run function douluo:gameplay/god/finalize
