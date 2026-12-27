tag @s remove dl_gt_defeated
function douluo:gameplay/god/ensure_realm
tag @s remove dl_gt_food_boss_spawned
execute in douluo:god_realm run tp @s 30.5 -20.0 53.5 180 0
tellraw @s {"text":"【食神宴阁】已返回试炼场，当前进度已保留。","color":"gold","italic":false}
