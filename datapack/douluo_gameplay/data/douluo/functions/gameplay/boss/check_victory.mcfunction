# 性能：当前维度没有任何 Boss 锚点时直接跳过 13 组胜利检测；有锚点时仍执行原 check_victory_scan 逻辑
execute if entity @e[type=minecraft:marker,tag=dl_boss_anchor] run function douluo:gameplay/boss/check_victory_scan