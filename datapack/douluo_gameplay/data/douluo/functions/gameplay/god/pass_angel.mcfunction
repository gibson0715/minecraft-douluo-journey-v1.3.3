function douluo:gameplay/god/trial_adds_clean
scoreboard players set @s dl_god_trial 0
scoreboard players set @s dl_god_trial_p 0
execute in douluo:god_realm run kill @e[type=!minecraft:player,tag=dl_gt_angel_boss]
tag @s remove dl_gt_angel_boss_spawned
title @s title {"text":"天 使 试 炼 · 圆 满","color":"gold","bold":true}
title @s subtitle {"text":"圣光洗礼 · 天使神位传承","color":"yellow"}
title @s times 8 55 18
playsound douluo:true_body master @s ~ ~ ~ 1.0 0.95
function douluo:gameplay/god/ascend_angel
execute in douluo:god_realm run tp @s 0.5 -20.0 0.5 0 0
