execute unless data storage douluo:seagod tickets.c0 store success storage douluo:seagod tickets.c0 byte 1 run forceload add -128 96
execute unless data storage douluo:seagod tickets.c1 store success storage douluo:seagod tickets.c1 byte 1 run forceload add -128 112
execute unless data storage douluo:seagod tickets.c2 store success storage douluo:seagod tickets.c2 byte 1 run forceload add -128 128
execute unless data storage douluo:seagod tickets.c3 store success storage douluo:seagod tickets.c3 byte 1 run forceload add -112 80
execute unless data storage douluo:seagod tickets.c4 store success storage douluo:seagod tickets.c4 byte 1 run forceload add -112 96
execute unless data storage douluo:seagod tickets.c5 store success storage douluo:seagod tickets.c5 byte 1 run forceload add -112 112
execute unless data storage douluo:seagod tickets.c6 store success storage douluo:seagod tickets.c6 byte 1 run forceload add -112 128
execute unless data storage douluo:seagod tickets.c7 store success storage douluo:seagod tickets.c7 byte 1 run forceload add -96 80
execute unless data storage douluo:seagod tickets.c8 store success storage douluo:seagod tickets.c8 byte 1 run forceload add -96 96
execute unless data storage douluo:seagod tickets.c9 store success storage douluo:seagod tickets.c9 byte 1 run forceload add -96 112
execute unless data storage douluo:seagod tickets.c10 store success storage douluo:seagod tickets.c10 byte 1 run forceload add -96 128
execute unless data storage douluo:seagod tickets.c11 store success storage douluo:seagod tickets.c11 byte 1 run forceload add -80 96
execute unless data storage douluo:seagod tickets.c12 store success storage douluo:seagod tickets.c12 byte 1 run forceload add -80 112
execute unless data storage douluo:seagod tickets.c13 store success storage douluo:seagod tickets.c13 byte 1 run forceload add -80 128
execute if data storage douluo:seagod settled if data storage douluo:seagod shell if loaded -128 -20 96 if loaded -128 -20 112 if loaded -128 -20 128 if loaded -112 -20 80 if loaded -112 -20 96 if loaded -112 -20 112 if loaded -112 -20 128 if loaded -96 -20 80 if loaded -96 -20 96 if loaded -96 -20 112 if loaded -96 -20 128 if loaded -80 -20 96 if loaded -80 -20 112 if loaded -80 -20 128 run function douluo:gameplay/seagod/build/island_7
execute if data storage douluo:seagod settled unless data storage douluo:seagod shell if loaded -128 -20 96 if loaded -128 -20 112 if loaded -128 -20 128 if loaded -112 -20 80 if loaded -112 -20 96 if loaded -112 -20 112 if loaded -112 -20 128 if loaded -96 -20 80 if loaded -96 -20 96 if loaded -96 -20 112 if loaded -96 -20 128 if loaded -80 -20 96 if loaded -80 -20 112 if loaded -80 -20 128 run function douluo:gameplay/seagod/build/shell_7
execute if loaded -128 -20 96 if loaded -128 -20 112 if loaded -128 -20 128 if loaded -112 -20 80 if loaded -112 -20 96 if loaded -112 -20 112 if loaded -112 -20 128 if loaded -96 -20 80 if loaded -96 -20 96 if loaded -96 -20 112 if loaded -96 -20 128 if loaded -80 -20 96 if loaded -80 -20 112 if loaded -80 -20 128 run data modify storage douluo:seagod settled set value 1b
execute unless data storage douluo:seagod done unless score #sgWait dl_tick matches 200.. run return 0
execute if data storage douluo:seagod {tickets:{c0:1b}} run forceload remove -128 96
execute if data storage douluo:seagod {tickets:{c1:1b}} run forceload remove -128 112
execute if data storage douluo:seagod {tickets:{c2:1b}} run forceload remove -128 128
execute if data storage douluo:seagod {tickets:{c3:1b}} run forceload remove -112 80
execute if data storage douluo:seagod {tickets:{c4:1b}} run forceload remove -112 96
execute if data storage douluo:seagod {tickets:{c5:1b}} run forceload remove -112 112
execute if data storage douluo:seagod {tickets:{c6:1b}} run forceload remove -112 128
execute if data storage douluo:seagod {tickets:{c7:1b}} run forceload remove -96 80
execute if data storage douluo:seagod {tickets:{c8:1b}} run forceload remove -96 96
execute if data storage douluo:seagod {tickets:{c9:1b}} run forceload remove -96 112
execute if data storage douluo:seagod {tickets:{c10:1b}} run forceload remove -96 128
execute if data storage douluo:seagod {tickets:{c11:1b}} run forceload remove -80 96
execute if data storage douluo:seagod {tickets:{c12:1b}} run forceload remove -80 112
execute if data storage douluo:seagod {tickets:{c13:1b}} run forceload remove -80 128
data remove storage douluo:seagod tickets
data remove storage douluo:seagod settled
data remove storage douluo:seagod shell
scoreboard players set #sgWait dl_tick 0
execute unless data storage douluo:seagod done run return 0
data remove storage douluo:seagod done
data modify storage douluo:seagod page set value 8
