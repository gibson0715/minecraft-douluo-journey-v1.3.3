# v1.3.4 一次性重建第二步（global/second_tick 调用，执行源在主世界，因此每条命令显式切换维度）
execute in douluo:seagod_realm run function douluo:gameplay/seagod/cleanup_v36
execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_decor]
execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_mob]
execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_guardian]
execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_bosai]
execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_t4_boss]
execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_t8_boss]
execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_sea_beast]
execute in douluo:seagod_realm run kill @e[type=minecraft:marker,tag=dl_sg_realm_built_v36]
execute in douluo:seagod_realm run function douluo:gameplay/seagod/build_realm
data modify storage douluo:seagod built set value 1b
data remove storage douluo:seagod loading
execute in douluo:seagod_realm run forceload remove -176 -176 176 176
