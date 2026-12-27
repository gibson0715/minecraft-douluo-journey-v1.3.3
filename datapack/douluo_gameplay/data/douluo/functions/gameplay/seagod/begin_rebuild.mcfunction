# v1.3.4 一次性重建第一步：标记 loading 并强制加载旧版中心范围，下一秒由 global/second_tick 执行 finish_rebuild
data modify storage douluo:seagod loading set value 1b
execute in douluo:seagod_realm run forceload add -176 -176 176 176
