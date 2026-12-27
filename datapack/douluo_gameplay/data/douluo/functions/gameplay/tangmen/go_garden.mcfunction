# Do not start a fresh encounter while the ground is still under construction.
execute unless score #tm_built dl_tm_built matches 1 unless score #tm_build dl_tmp matches 1.. run function douluo:gameplay/tangmen/build_all
execute unless score #tm_built dl_tm_built matches 1 run tellraw @s {"text":"秘境尚在凝聚，请稍后再试。","color":"yellow"}
execute unless score #tm_built dl_tm_built matches 1 run return 0
execute in douluo:tangmen_realm run tp @s 38.5 -16.0 56.5 -90 0
title @s title {"text":"冰 火 两 仪 眼","color":"aqua","bold":true}
title @s subtitle {"text":"去药园深处找独孤博","color":"gray"}
title @s times 6 35 10
tellraw @s {"text":"你踏入冰火两仪眼药园，寒热两股气息扑面而来。独孤博在泉眼东侧等你。","color":"aqua","bold":false,"italic":false}
