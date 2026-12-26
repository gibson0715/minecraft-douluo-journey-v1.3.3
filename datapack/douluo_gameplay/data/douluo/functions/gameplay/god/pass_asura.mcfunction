function douluo:gameplay/god/trial_adds_clean
scoreboard players set @s dl_god_trial 0
scoreboard players set @s dl_god_trial_p 0
execute in douluo:god_realm run kill @e[type=!minecraft:player,tag=dl_gt_asura_boss]
tag @s remove dl_gt_asura_boss_spawned
title @s title {"text":"修 罗 试 炼 · 圆 满","color":"dark_red","bold":true}
title @s subtitle {"text":"剑意归心 · 修罗神位传承","color":"gold"}
title @s times 8 55 18
playsound douluo:true_body master @s ~ ~ ~ 1.0 0.8
function douluo:gameplay/god/ascend_asura
execute in douluo:god_realm run tp @s 0.5 -20.0 0.5 0 0
