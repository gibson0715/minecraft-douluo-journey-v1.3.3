tag @s add dl_sg_active
tag @s add dl_sg_fresh
tag @s add dl_sg_t3
scoreboard players set @s dl_seagod_p 0
scoreboard players set @s dl_seagod_t 0
execute as @s at @s in douluo:seagod_realm run tp @s 143.5 -20.0 -45.5 0.0 0
effect give @s minecraft:water_breathing 10 0 true
title @s title {"text":"第三考 · 潮汐炼体","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"第三岛 · 沉银台上承受潮汐冲刷 · 坚持 60 秒","color":"gold","italic":false}
title @s times 8 55 16
tellraw @s {"text":"【第三考·潮汐炼体】第三岛。站上潮池中央的沉银台，每 10 秒会有一道潮汐重压袭来；离开沉银台计时归零，坚持 60 秒即通过。","color":"aqua","italic":false}
