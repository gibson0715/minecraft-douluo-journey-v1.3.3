kill @e[type=minecraft:snowball,distance=..5,sort=nearest,limit=1]
execute if score #cmd dl_tmp matches 2201 run function douluo:gameplay/items/refund/common_coin_gold
execute if score #cmd dl_tmp matches 2202 run function douluo:gameplay/items/refund/common_coin_silver
execute if score #cmd dl_tmp matches 2203 run function douluo:gameplay/items/refund/common_coin_copper
execute if score #cmd dl_tmp matches 2217 run function douluo:gameplay/items/refund/common_ring_crystal
execute if score #cmd dl_tmp matches 2218 run function douluo:gameplay/items/refund/common_bone_shard
