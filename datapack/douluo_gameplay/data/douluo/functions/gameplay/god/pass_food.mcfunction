scoreboard players set @s dl_god_trial 0
scoreboard players set @s dl_god_trial_p 0
tag @s remove dl_gt_food_done_1
tag @s remove dl_gt_food_done_2
tag @s remove dl_gt_food_done_3
tag @s remove dl_gt_food_done_4
tag @s remove dl_gt_food_done_5
title @s title {"text":"食 神 试 炼 · 圆 满","color":"gold","bold":true}
title @s subtitle {"text":"五味调和 · 食神神位传承","color":"yellow"}
title @s times 8 55 18
playsound douluo:true_body master @s ~ ~ ~ 1.0 1.05
function douluo:gameplay/god/ascend_food
execute in douluo:god_realm run tp @s 0.5 -20.0 0.5 0 0
