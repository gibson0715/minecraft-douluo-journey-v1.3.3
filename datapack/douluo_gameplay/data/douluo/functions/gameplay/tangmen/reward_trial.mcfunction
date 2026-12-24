scoreboard players set @s dl_tm_fight 0
tag @s remove dl_nofly
advancement grant @s only douluo:gameplay/tangmen/trial_win
execute in douluo:tangmen_realm run kill @e[tag=dl_boss_model_tangmen_trial]
execute in douluo:tangmen_realm run kill @e[tag=dl_boss_anchor_tangmen_trial]
execute if score @s dl_tm_story matches 2 run function douluo:gameplay/tangmen/reward_trial_first
execute unless score @s dl_tm_story matches 2 run function douluo:gameplay/tangmen/reward_trial_repeat
execute if score @s dl_tm_story matches 2 run scoreboard players set @s dl_tm_story 3
execute in douluo:tangmen_realm run tp @s 2.5 -16.0 24.5 180 0
