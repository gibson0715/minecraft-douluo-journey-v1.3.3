tag @s add dl_sg_active
tag @s add dl_sg_fresh
tag @s add dl_sg_t1
scoreboard players set @s dl_seagod_p 0
execute as @s at @s in douluo:seagod_realm run tp @s -16.5 -20.0 -149.5 -90.0 0
title @s title {"text":"第一考 · 海神之光","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"第一岛 · 踏上重压天梯 · 穿过四道威压门登顶","color":"gold","italic":false}
title @s times 8 55 16
tellraw @s {"text":"【第一考·海神之光】九岛链第一岛。沿石阶穿过 4 道威压门（越往上越沉重，滑落水面会回到起点），登顶即通过。","color":"aqua","italic":false}
