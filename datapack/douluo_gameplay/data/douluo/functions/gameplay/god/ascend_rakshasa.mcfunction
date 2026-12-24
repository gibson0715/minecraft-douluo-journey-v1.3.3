execute if score @s dl_god_done matches 1 run tellraw @s {"text":"你已继承神位，一位魂师只能拥有一个神位。","italic":false,"color":"red"}
execute if score @s dl_god_id matches 1.. run tellraw @s {"text":"你已继承神位，一位魂师只能拥有一个神位。","italic":false,"color":"red"}
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 0 run scoreboard players set @s dl_god_id 4
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 4 run tag @s add dl_god_rakshasa
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 4 run tellraw @s {"text":"深海魔鲸王的凶煞已被你镇压——你继承了「罗刹神」神位！","italic":false,"color":"gold","bold":true}
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 4 run advancement grant @s only douluo:gameplay/god/rakshasa
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 4 run function douluo:gameplay/god/finalize
