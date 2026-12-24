# v27 吸收失败（魂力不足 / 越级）：按备份的 NBT 把魂环原样掉在玩家脚边（保留年份、兽种、属性词条）
execute if data storage douluo:tmp ring run summon minecraft:item ~ ~1.2 ~ {Item:{id:"minecraft:snowball",Count:1b},Tags:["dl_ring_return"],PickupDelay:40s}
execute if data storage douluo:tmp ring run data modify entity @e[type=minecraft:item,tag=dl_ring_return,distance=..5,sort=nearest,limit=1] Item set from storage douluo:tmp ring
tag @e[type=minecraft:item,tag=dl_ring_return,distance=..5] remove dl_ring_return
data remove storage douluo:tmp ring
