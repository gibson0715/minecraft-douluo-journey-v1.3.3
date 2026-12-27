# Scheduled on the server. Never rely on the caller location or @s.
execute unless score #sc_build dl_tmp matches 1..16 run return 0
scoreboard players operation #sc_index dl_tmp = #sc_build dl_tmp
execute if score #sc_index dl_tmp matches 1..16 in douluo:scarlet_altar run function douluo:gameplay/storyline/scarlet/stream/area_00
execute if score #sc_build dl_tmp matches 1..16 run schedule function douluo:gameplay/storyline/scarlet/build_arena 1t replace
