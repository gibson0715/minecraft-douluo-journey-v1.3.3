execute if score @s dl_god_done matches 1 run tellraw @s {"text":"你已继承神位，一位魂师只能拥有一个神位。","italic":false,"color":"red"}
execute if score @s dl_god_id matches 1.. run tellraw @s {"text":"你已继承神位，一位魂师只能拥有一个神位。","italic":false,"color":"red"}
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 0 run scoreboard players set @s dl_god_id 5
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 5 run tag @s add dl_god_food
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 5 run tellraw @s {"text":"食神宴已成——你继承了「食神」神位！","italic":false,"color":"gold","bold":true}
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 5 run advancement grant @s only douluo:gameplay/god/food
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 5 run function douluo:gameplay/god/finalize
