execute in douluo:tangmen_realm run kill @e[type=!minecraft:player,tag=dl_boss_tangmen_trial]
execute in douluo:tangmen_realm run kill @e[tag=dl_boss_model_tangmen_trial]
execute in douluo:tangmen_realm run kill @e[tag=dl_boss_anchor_tangmen_trial]
scoreboard players set @s dl_tm_story 3
scoreboard players set @s dl_tm_fight 0
tag @s remove dl_nofly
advancement grant @s only douluo:gameplay/tangmen/quest
advancement grant @s only douluo:gameplay/tangmen/enter
advancement grant @s only douluo:gameplay/tangmen/trial_win
tellraw @s {"text":"已跳过唐门试炼（剧情阶段设为 3，可找守碑人前往药园）。","color":"gold","bold":false,"italic":false}
