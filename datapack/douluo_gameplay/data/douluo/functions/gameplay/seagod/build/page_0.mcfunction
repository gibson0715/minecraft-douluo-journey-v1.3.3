execute unless data storage douluo:seagod tickets.c0 store success storage douluo:seagod tickets.c0 byte 1 run forceload add -32 -16
execute unless data storage douluo:seagod tickets.c1 store success storage douluo:seagod tickets.c1 byte 1 run forceload add -32 0
execute unless data storage douluo:seagod tickets.c2 store success storage douluo:seagod tickets.c2 byte 1 run forceload add -16 -32
execute unless data storage douluo:seagod tickets.c3 store success storage douluo:seagod tickets.c3 byte 1 run forceload add -16 -16
execute unless data storage douluo:seagod tickets.c4 store success storage douluo:seagod tickets.c4 byte 1 run forceload add -16 0
execute unless data storage douluo:seagod tickets.c5 store success storage douluo:seagod tickets.c5 byte 1 run forceload add -16 16
execute unless data storage douluo:seagod tickets.c6 store success storage douluo:seagod tickets.c6 byte 1 run forceload add 0 -32
execute unless data storage douluo:seagod tickets.c7 store success storage douluo:seagod tickets.c7 byte 1 run forceload add 0 -16
execute unless data storage douluo:seagod tickets.c8 store success storage douluo:seagod tickets.c8 byte 1 run forceload add 0 0
execute unless data storage douluo:seagod tickets.c9 store success storage douluo:seagod tickets.c9 byte 1 run forceload add 0 16
execute unless data storage douluo:seagod tickets.c10 store success storage douluo:seagod tickets.c10 byte 1 run forceload add 16 -16
execute unless data storage douluo:seagod tickets.c11 store success storage douluo:seagod tickets.c11 byte 1 run forceload add 16 0
execute if data storage douluo:seagod settled if loaded -32 -20 -16 if loaded -32 -20 0 if loaded -16 -20 -32 if loaded -16 -20 -16 if loaded -16 -20 0 if loaded -16 -20 16 if loaded 0 -20 -32 if loaded 0 -20 -16 if loaded 0 -20 0 if loaded 0 -20 16 if loaded 16 -20 -16 if loaded 16 -20 0 run function douluo:gameplay/seagod/build/island_0
execute if loaded -32 -20 -16 if loaded -32 -20 0 if loaded -16 -20 -32 if loaded -16 -20 -16 if loaded -16 -20 0 if loaded -16 -20 16 if loaded 0 -20 -32 if loaded 0 -20 -16 if loaded 0 -20 0 if loaded 0 -20 16 if loaded 16 -20 -16 if loaded 16 -20 0 run data modify storage douluo:seagod settled set value 1b
execute unless data storage douluo:seagod done unless score #sgWait dl_tick matches 200.. run return 0
execute if data storage douluo:seagod {tickets:{c0:1b}} run forceload remove -32 -16
execute if data storage douluo:seagod {tickets:{c1:1b}} run forceload remove -32 0
execute if data storage douluo:seagod {tickets:{c2:1b}} run forceload remove -16 -32
execute if data storage douluo:seagod {tickets:{c3:1b}} run forceload remove -16 -16
execute if data storage douluo:seagod {tickets:{c4:1b}} run forceload remove -16 0
execute if data storage douluo:seagod {tickets:{c5:1b}} run forceload remove -16 16
execute if data storage douluo:seagod {tickets:{c6:1b}} run forceload remove 0 -32
execute if data storage douluo:seagod {tickets:{c7:1b}} run forceload remove 0 -16
execute if data storage douluo:seagod {tickets:{c8:1b}} run forceload remove 0 0
execute if data storage douluo:seagod {tickets:{c9:1b}} run forceload remove 0 16
execute if data storage douluo:seagod {tickets:{c10:1b}} run forceload remove 16 -16
execute if data storage douluo:seagod {tickets:{c11:1b}} run forceload remove 16 0
data remove storage douluo:seagod tickets
data remove storage douluo:seagod settled
scoreboard players set #sgWait dl_tick 0
execute unless data storage douluo:seagod done run return 0
data remove storage douluo:seagod done
data modify storage douluo:seagod page set value 1
