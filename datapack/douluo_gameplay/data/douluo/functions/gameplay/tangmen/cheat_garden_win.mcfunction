execute in douluo:tangmen_realm run kill @e[type=!minecraft:player,tag=dl_boss_garden_guardian]
execute in douluo:tangmen_realm run kill @e[tag=dl_boss_model_garden_guardian]
execute in douluo:tangmen_realm run kill @e[tag=dl_boss_anchor_garden_guardian]
scoreboard players set @s dl_tm_story 5
scoreboard players set @s dl_tm_fight 0
scoreboard players set @s dl_tm_harvest 0
tag @s remove dl_nofly
advancement grant @s only douluo:gameplay/tangmen/quest
advancement grant @s only douluo:gameplay/tangmen/enter
advancement grant @s only douluo:gameplay/tangmen/trial_win
advancement grant @s only douluo:gameplay/tangmen/garden_win
tellraw @s {"text":"已跳过药园守护兽（剧情阶段设为 5，药园开放，可向独孤博采集药草）。","color":"gold","bold":false,"italic":false}
