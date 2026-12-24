execute if score @s dl_god_done matches 1 run tellraw @s {"text":"你已继承神位，一位魂师只能拥有一个神位。","italic":false,"color":"red"}
execute if score @s dl_god_id matches 1.. run tellraw @s {"text":"你已继承神位，一位魂师只能拥有一个神位。","italic":false,"color":"red"}
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 0 run scoreboard players set @s dl_god_id 2
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 2 run tag @s add dl_god_asura
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 2 run tellraw @s {"text":"百胜杀神、觉醒杀神领域并击败杀戮之王唐晨——你继承了「修罗神」神位！","italic":false,"color":"gold","bold":true}
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 2 run advancement grant @s only douluo:gameplay/god/asura
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 2 run function douluo:gameplay/god/finalize
