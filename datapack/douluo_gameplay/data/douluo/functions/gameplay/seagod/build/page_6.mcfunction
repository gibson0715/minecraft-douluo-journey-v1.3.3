execute unless data storage douluo:seagod tickets.c0 store success storage douluo:seagod tickets.c0 byte 1 run forceload add -32 128
execute unless data storage douluo:seagod tickets.c1 store success storage douluo:seagod tickets.c1 byte 1 run forceload add -32 144
execute unless data storage douluo:seagod tickets.c2 store success storage douluo:seagod tickets.c2 byte 1 run forceload add -32 160
execute unless data storage douluo:seagod tickets.c3 store success storage douluo:seagod tickets.c3 byte 1 run forceload add -16 112
execute unless data storage douluo:seagod tickets.c4 store success storage douluo:seagod tickets.c4 byte 1 run forceload add -16 128
execute unless data storage douluo:seagod tickets.c5 store success storage douluo:seagod tickets.c5 byte 1 run forceload add -16 144
execute unless data storage douluo:seagod tickets.c6 store success storage douluo:seagod tickets.c6 byte 1 run forceload add -16 160
execute unless data storage douluo:seagod tickets.c7 store success storage douluo:seagod tickets.c7 byte 1 run forceload add 0 112
execute unless data storage douluo:seagod tickets.c8 store success storage douluo:seagod tickets.c8 byte 1 run forceload add 0 128
execute unless data storage douluo:seagod tickets.c9 store success storage douluo:seagod tickets.c9 byte 1 run forceload add 0 144
execute unless data storage douluo:seagod tickets.c10 store success storage douluo:seagod tickets.c10 byte 1 run forceload add 0 160
execute unless data storage douluo:seagod tickets.c11 store success storage douluo:seagod tickets.c11 byte 1 run forceload add 16 128
execute unless data storage douluo:seagod tickets.c12 store success storage douluo:seagod tickets.c12 byte 1 run forceload add 16 144
execute unless data storage douluo:seagod tickets.c13 store success storage douluo:seagod tickets.c13 byte 1 run forceload add 16 160
execute if data storage douluo:seagod settled if loaded -32 -20 128 if loaded -32 -20 144 if loaded -32 -20 160 if loaded -16 -20 112 if loaded -16 -20 128 if loaded -16 -20 144 if loaded -16 -20 160 if loaded 0 -20 112 if loaded 0 -20 128 if loaded 0 -20 144 if loaded 0 -20 160 if loaded 16 -20 128 if loaded 16 -20 144 if loaded 16 -20 160 run function douluo:gameplay/seagod/build/island_6
execute if loaded -32 -20 128 if loaded -32 -20 144 if loaded -32 -20 160 if loaded -16 -20 112 if loaded -16 -20 128 if loaded -16 -20 144 if loaded -16 -20 160 if loaded 0 -20 112 if loaded 0 -20 128 if loaded 0 -20 144 if loaded 0 -20 160 if loaded 16 -20 128 if loaded 16 -20 144 if loaded 16 -20 160 run data modify storage douluo:seagod settled set value 1b
execute unless data storage douluo:seagod done unless score #sgWait dl_tick matches 200.. run return 0
execute if data storage douluo:seagod {tickets:{c0:1b}} run forceload remove -32 128
execute if data storage douluo:seagod {tickets:{c1:1b}} run forceload remove -32 144
execute if data storage douluo:seagod {tickets:{c2:1b}} run forceload remove -32 160
execute if data storage douluo:seagod {tickets:{c3:1b}} run forceload remove -16 112
execute if data storage douluo:seagod {tickets:{c4:1b}} run forceload remove -16 128
execute if data storage douluo:seagod {tickets:{c5:1b}} run forceload remove -16 144
execute if data storage douluo:seagod {tickets:{c6:1b}} run forceload remove -16 160
execute if data storage douluo:seagod {tickets:{c7:1b}} run forceload remove 0 112
execute if data storage douluo:seagod {tickets:{c8:1b}} run forceload remove 0 128
execute if data storage douluo:seagod {tickets:{c9:1b}} run forceload remove 0 144
execute if data storage douluo:seagod {tickets:{c10:1b}} run forceload remove 0 160
execute if data storage douluo:seagod {tickets:{c11:1b}} run forceload remove 16 128
execute if data storage douluo:seagod {tickets:{c12:1b}} run forceload remove 16 144
execute if data storage douluo:seagod {tickets:{c13:1b}} run forceload remove 16 160
data remove storage douluo:seagod tickets
data remove storage douluo:seagod settled
scoreboard players set #sgWait dl_tick 0
execute unless data storage douluo:seagod done run return 0
data remove storage douluo:seagod done
data modify storage douluo:seagod page set value 7
