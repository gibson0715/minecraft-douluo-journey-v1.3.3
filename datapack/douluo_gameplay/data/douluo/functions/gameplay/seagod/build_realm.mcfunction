# Snapshot the page so a successful batch never falls through to the following one.
execute unless dimension douluo:seagod_realm run return 0
execute unless data storage douluo:seagod {loading:1b} run return 0
execute store result score #sgPage dl_tick run data get storage douluo:seagod page
scoreboard players add #sgWait dl_tick 1
execute if score #sgPage dl_tick matches -2 run function douluo:gameplay/seagod/build/probe
execute if score #sgPage dl_tick matches -1 run function douluo:gameplay/seagod/build/legacy
execute if score #sgPage dl_tick matches 0 run function douluo:gameplay/seagod/build/page_0
execute if score #sgPage dl_tick matches 1 run function douluo:gameplay/seagod/build/page_1
execute if score #sgPage dl_tick matches 2 run function douluo:gameplay/seagod/build/page_2
execute if score #sgPage dl_tick matches 3 run function douluo:gameplay/seagod/build/page_3
execute if score #sgPage dl_tick matches 4 run function douluo:gameplay/seagod/build/page_4
execute if score #sgPage dl_tick matches 5 run function douluo:gameplay/seagod/build/page_5
execute if score #sgPage dl_tick matches 6 run function douluo:gameplay/seagod/build/page_6
execute if score #sgPage dl_tick matches 7 run function douluo:gameplay/seagod/build/page_7
execute if score #sgPage dl_tick matches 8 run function douluo:gameplay/seagod/build/page_8
execute if score #sgPage dl_tick matches 9 run function douluo:gameplay/seagod/build/page_9
