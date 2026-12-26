function douluo:gameplay/god/trial_adds_clean
scoreboard players set @s dl_god_trial 0
scoreboard players set @s dl_god_trial_p 0
execute in douluo:god_realm run kill @e[type=!minecraft:player,tag=dl_gt_rakshasa_boss]
tag @s remove dl_gt_rakshasa_boss_spawned
title @s title {"text":"罗 刹 试 炼 · 圆 满","color":"dark_purple","bold":true}
title @s subtitle {"text":"魔渊归于沉寂 · 罗刹神位传承","color":"gold"}
title @s times 8 55 18
playsound douluo:true_body master @s ~ ~ ~ 1.0 0.7
function douluo:gameplay/god/ascend_rakshasa
execute in douluo:god_realm run tp @s 0.5 -20.0 0.5 0 0
