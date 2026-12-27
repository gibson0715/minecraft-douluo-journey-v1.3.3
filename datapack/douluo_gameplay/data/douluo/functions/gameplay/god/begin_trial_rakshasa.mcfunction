tag @s remove dl_gt_defeated
function douluo:gameplay/god/trial_adds_clean
scoreboard players set @s dl_god_trial 4
scoreboard players set @s dl_god_trial_p 0
tag @s remove dl_gt_asura_boss_spawned
tag @s remove dl_gt_angel_boss_spawned
tag @s remove dl_gt_rakshasa_boss_spawned
tag @s remove dl_gt_food_done_1
tag @s remove dl_gt_food_done_2
tag @s remove dl_gt_food_done_3
tag @s remove dl_gt_food_done_4
tag @s remove dl_gt_food_done_5
function douluo:gameplay/god/ensure_realm
execute in douluo:god_realm run tp @s -30.5 -20.0 52.5 180 0
title @s title {"text":"神 位 考 验 · 罗刹魔殿","color":"gold","bold":true,"italic":false}
title @s subtitle {"text":"主线已完结 · 完成神域试炼以继承神位","color":"yellow","italic":false}
tellraw @s {"text":"【罗刹魔殿】试炼已开启。按 ","color":"gold","italic":false,"extra":[{"keybind":"key.douluoui.leave"},{"text":" 可暂时离开神域，进度会保留；回到对应 NPC 处可继续试炼。"}]}
