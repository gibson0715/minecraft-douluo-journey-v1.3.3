scoreboard players set @s dl_tm_fight 0
tag @s remove dl_nofly
advancement grant @s only douluo:gameplay/tangmen/garden_win
execute in douluo:tangmen_realm run kill @e[tag=dl_boss_model_garden_guardian]
execute in douluo:tangmen_realm run kill @e[tag=dl_boss_anchor_garden_guardian]
execute if score @s dl_tm_story matches 4 run function douluo:gameplay/tangmen/reward_garden_first
execute unless score @s dl_tm_story matches 4 run function douluo:gameplay/tangmen/reward_garden_repeat
execute if score @s dl_tm_story matches 4 run scoreboard players set @s dl_tm_story 5
execute in douluo:tangmen_realm run tp @s 38.5 -16.0 56.5 -90 0
