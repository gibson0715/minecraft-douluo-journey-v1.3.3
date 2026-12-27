# gameplay/tick drives this once. Upgrade an interrupted sequential build without reusing its old index.
execute unless score #tm_worker dl_tmp matches 1 run function douluo:gameplay/tangmen/build_all
# Snapshot for both levels of dispatch. advance can only affect the next tick.
scoreboard players operation #tm_index dl_tmp = #tm_build dl_tmp
execute if score #tm_index dl_tmp matches 1..12 in douluo:tangmen_realm run function douluo:gameplay/tangmen/stream/area_00
execute if score #tm_index dl_tmp matches 13..24 in douluo:tangmen_realm run function douluo:gameplay/tangmen/stream/area_01
execute if score #tm_index dl_tmp matches 25..36 in douluo:tangmen_realm run function douluo:gameplay/tangmen/stream/area_02
execute if score #tm_index dl_tmp matches 37..48 in douluo:tangmen_realm run function douluo:gameplay/tangmen/stream/area_03
execute if score #tm_index dl_tmp matches 49..60 in douluo:tangmen_realm run function douluo:gameplay/tangmen/stream/area_04
execute if score #tm_index dl_tmp matches 61..72 in douluo:tangmen_realm run function douluo:gameplay/tangmen/stream/area_05
execute if score #tm_index dl_tmp matches 73..84 in douluo:tangmen_realm run function douluo:gameplay/tangmen/stream/area_06
execute if score #tm_index dl_tmp matches 85..96 in douluo:tangmen_realm run function douluo:gameplay/tangmen/stream/area_07
execute if score #tm_index dl_tmp matches 97..108 in douluo:tangmen_realm run function douluo:gameplay/tangmen/stream/area_08
execute if score #tm_index dl_tmp matches 109..119 in douluo:tangmen_realm run function douluo:gameplay/tangmen/stream/area_09
