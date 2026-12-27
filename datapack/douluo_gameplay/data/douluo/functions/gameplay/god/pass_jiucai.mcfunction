scoreboard players set @s dl_god_trial 0
scoreboard players set @s dl_god_trial_p 0
clear @s minecraft:red_dye 1
clear @s minecraft:orange_dye 1
clear @s minecraft:yellow_dye 1
clear @s #douluo:jiucai_green 1
clear @s minecraft:blue_dye 1
clear @s minecraft:purple_dye 1
clear @s minecraft:magenta_dye 1
clear @s minecraft:cyan_dye 1
clear @s minecraft:pink_dye 1
title @s title {"text":"九 彩 试 炼 · 圆 满","color":"light_purple","bold":true}
title @s subtitle {"text":"九色归一 · 九彩神女神位传承","color":"gold"}
title @s times 8 55 18
playsound douluo:true_body master @s ~ ~ ~ 1.0 1.15
function douluo:gameplay/god/ascend_jiucai
execute in douluo:god_realm run tp @s 0.5 -20.0 0.5 0 0
