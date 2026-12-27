execute unless data storage douluo:seagod tickets.c0 store success storage douluo:seagod tickets.c0 byte 1 run forceload add -176 -64
execute unless data storage douluo:seagod tickets.c1 store success storage douluo:seagod tickets.c1 byte 1 run forceload add -176 -48
execute unless data storage douluo:seagod tickets.c2 store success storage douluo:seagod tickets.c2 byte 1 run forceload add -176 -32
execute unless data storage douluo:seagod tickets.c3 store success storage douluo:seagod tickets.c3 byte 1 run forceload add -160 -80
execute unless data storage douluo:seagod tickets.c4 store success storage douluo:seagod tickets.c4 byte 1 run forceload add -160 -64
execute unless data storage douluo:seagod tickets.c5 store success storage douluo:seagod tickets.c5 byte 1 run forceload add -160 -48
execute unless data storage douluo:seagod tickets.c6 store success storage douluo:seagod tickets.c6 byte 1 run forceload add -160 -32
execute unless data storage douluo:seagod tickets.c7 store success storage douluo:seagod tickets.c7 byte 1 run forceload add -144 -80
execute unless data storage douluo:seagod tickets.c8 store success storage douluo:seagod tickets.c8 byte 1 run forceload add -144 -64
execute unless data storage douluo:seagod tickets.c9 store success storage douluo:seagod tickets.c9 byte 1 run forceload add -144 -48
execute unless data storage douluo:seagod tickets.c10 store success storage douluo:seagod tickets.c10 byte 1 run forceload add -144 -32
execute unless data storage douluo:seagod tickets.c11 store success storage douluo:seagod tickets.c11 byte 1 run forceload add -128 -64
execute unless data storage douluo:seagod tickets.c12 store success storage douluo:seagod tickets.c12 byte 1 run forceload add -128 -48
execute unless data storage douluo:seagod tickets.c13 store success storage douluo:seagod tickets.c13 byte 1 run forceload add -128 -32
execute if data storage douluo:seagod settled if loaded -176 -20 -64 if loaded -176 -20 -48 if loaded -176 -20 -32 if loaded -160 -20 -80 if loaded -160 -20 -64 if loaded -160 -20 -48 if loaded -160 -20 -32 if loaded -144 -20 -80 if loaded -144 -20 -64 if loaded -144 -20 -48 if loaded -144 -20 -32 if loaded -128 -20 -64 if loaded -128 -20 -48 if loaded -128 -20 -32 run function douluo:gameplay/seagod/build/island_9
execute if loaded -176 -20 -64 if loaded -176 -20 -48 if loaded -176 -20 -32 if loaded -160 -20 -80 if loaded -160 -20 -64 if loaded -160 -20 -48 if loaded -160 -20 -32 if loaded -144 -20 -80 if loaded -144 -20 -64 if loaded -144 -20 -48 if loaded -144 -20 -32 if loaded -128 -20 -64 if loaded -128 -20 -48 if loaded -128 -20 -32 run data modify storage douluo:seagod settled set value 1b
execute unless data storage douluo:seagod done unless score #sgWait dl_tick matches 200.. run return 0
execute if data storage douluo:seagod {tickets:{c0:1b}} run forceload remove -176 -64
execute if data storage douluo:seagod {tickets:{c1:1b}} run forceload remove -176 -48
execute if data storage douluo:seagod {tickets:{c2:1b}} run forceload remove -176 -32
execute if data storage douluo:seagod {tickets:{c3:1b}} run forceload remove -160 -80
execute if data storage douluo:seagod {tickets:{c4:1b}} run forceload remove -160 -64
execute if data storage douluo:seagod {tickets:{c5:1b}} run forceload remove -160 -48
execute if data storage douluo:seagod {tickets:{c6:1b}} run forceload remove -160 -32
execute if data storage douluo:seagod {tickets:{c7:1b}} run forceload remove -144 -80
execute if data storage douluo:seagod {tickets:{c8:1b}} run forceload remove -144 -64
execute if data storage douluo:seagod {tickets:{c9:1b}} run forceload remove -144 -48
execute if data storage douluo:seagod {tickets:{c10:1b}} run forceload remove -144 -32
execute if data storage douluo:seagod {tickets:{c11:1b}} run forceload remove -128 -64
execute if data storage douluo:seagod {tickets:{c12:1b}} run forceload remove -128 -48
execute if data storage douluo:seagod {tickets:{c13:1b}} run forceload remove -128 -32
data remove storage douluo:seagod tickets
data remove storage douluo:seagod settled
scoreboard players set #sgWait dl_tick 0
execute unless data storage douluo:seagod done run return 0
data remove storage douluo:seagod done
data remove storage douluo:seagod page
data modify storage douluo:seagod layout set value 141
data modify storage douluo:seagod built set value 1b
data remove storage douluo:seagod loading
