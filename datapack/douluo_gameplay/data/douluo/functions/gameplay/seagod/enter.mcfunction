function douluo:gameplay/seagod/ensure_realm
execute unless score @s dl_seagod matches 1..10 run tag @s remove dl_sg_pending
execute if score @s dl_seagod matches 0 run tellraw @s {"text":"你尚未开启海神九考，请先在波塞西处接受九考（需魂力 70 级）。","color":"yellow","italic":false}
execute unless score @s dl_seagod matches 1..10 run return 0
execute unless data storage douluo:seagod {built:1b,layout:141} run tag @s add dl_sg_pending
execute unless data storage douluo:seagod {built:1b,layout:141} run tellraw @s {"text":"海神领域正在逐岛凝聚，完成后将自动进入。","color":"aqua"}
execute unless data storage douluo:seagod {built:1b,layout:141} run return 0
tag @s remove dl_sg_pending
execute as @s at @s in douluo:seagod_realm if score @s dl_seagod matches 1 run tp @s -16.5 -20.0 -149.5 -90.0 0
execute as @s at @s in douluo:seagod_realm if score @s dl_seagod matches 2 run tp @s 96.5 -20.0 -90.5 180.0 0
execute as @s at @s in douluo:seagod_realm if score @s dl_seagod matches 3 run tp @s 143.5 -20.0 -45.5 0.0 0
execute as @s at @s in douluo:seagod_realm if score @s dl_seagod matches 4 run tp @s 143.5 -20.0 58.5 180.0 0
execute as @s at @s in douluo:seagod_realm if score @s dl_seagod matches 5 run tp @s 96.5 -20.0 115.5 0.0 0
execute as @s at @s in douluo:seagod_realm if score @s dl_seagod matches 6 run tp @s 0.5 -20.0 160.5 180.0 0
execute as @s at @s in douluo:seagod_realm if score @s dl_seagod matches 7 run tp @s -95.5 -20.0 125.5 180.0 0
execute as @s at @s in douluo:seagod_realm if score @s dl_seagod matches 8 run tp @s -142.5 -20.0 60.5 180.0 0
execute as @s at @s in douluo:seagod_realm if score @s dl_seagod matches 9 run tp @s -162.5 -20.0 -45.5 -90.0 0
execute as @s at @s in douluo:seagod_realm if score @s dl_seagod matches 10 run tp @s 0.5 -20 8.5 180 0
execute as @s at @s in douluo:seagod_realm if score @s dl_seagod matches 9 run function douluo:gameplay/seagod/trial9_show
