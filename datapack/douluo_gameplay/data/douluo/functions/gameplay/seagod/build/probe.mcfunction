execute unless data storage douluo:seagod tickets.c0 store success storage douluo:seagod tickets.c0 byte 1 run forceload add 0 0
execute if data storage douluo:seagod settled if loaded 0 -20 0 run data modify storage douluo:seagod done set value 1b
execute if loaded 0 -20 0 run data modify storage douluo:seagod settled set value 1b
execute unless data storage douluo:seagod done unless score #sgWait dl_tick matches 200.. run return 0
execute if data storage douluo:seagod {tickets:{c0:1b}} run forceload remove 0 0
data remove storage douluo:seagod tickets
data remove storage douluo:seagod settled
scoreboard players set #sgWait dl_tick 0
execute unless data storage douluo:seagod done run return 0
data remove storage douluo:seagod done
data modify storage douluo:seagod page set value -1
execute unless entity @e[type=minecraft:marker,tag=dl_sg_realm_built_v36,distance=..120] run data modify storage douluo:seagod page set value 0
