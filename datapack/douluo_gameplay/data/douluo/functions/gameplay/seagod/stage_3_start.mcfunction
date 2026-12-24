tag @s add dl_sg_t3
scoreboard players set @s dl_seagod_p 0
execute as @s at @s in douluo:seagod_realm run tp @s 0.5 -19 -32.5 180 0
title @s title {"text":"第三考 · 潮汐炼体","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"沉银柱上承受潮汐冲刷 · 坚持 60 秒","color":"gold","italic":false}
title @s times 8 55 16
tellraw @s {"text":"【第三考·潮汐炼体】站上沉银柱平台，在潮汐冲刷下坚持 60 秒。离开平台范围会让计时归零。","color":"aqua","italic":false}
