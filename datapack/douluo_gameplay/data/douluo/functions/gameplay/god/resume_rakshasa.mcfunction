function douluo:gameplay/god/ensure_realm
tag @s remove dl_gt_rakshasa_boss_spawned
execute in douluo:god_realm run kill @e[type=!minecraft:player,tag=dl_gt_boss]
execute in douluo:god_realm run tp @s -30.5 -20.0 52.5 180 0
tellraw @s {"text":"【罗刹魔殿】已返回试炼场，当前进度已保留。","color":"gold","italic":false}
