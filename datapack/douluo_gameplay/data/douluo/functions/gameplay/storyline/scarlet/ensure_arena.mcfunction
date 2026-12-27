# Repeated clicks and multiple players share the existing cursor and ticket.
schedule function douluo:gameplay/storyline/scarlet/build_arena 1t replace
execute if score #sc_build dl_tmp matches 1..16 run return 0
execute unless score #sc_job dl_tmp matches 1.. run scoreboard objectives add dl_sc_gate dummy
scoreboard players add #sc_job dl_tmp 1
scoreboard players set #sc_wait dl_tmp 0
scoreboard players set #sc_owned dl_tmp 0
scoreboard players set #sc_asked dl_tmp 0
scoreboard players set #sc_slice dl_tmp 0
scoreboard players set #sc_build dl_tmp 1
# The center (16) contains the entry and boss. Recheck only that chunk on later visits.
execute if score #sc_verified dl_tmp matches 1 run scoreboard players set #sc_build dl_tmp 16
execute if score #sc_resume dl_tmp matches 1..16 run scoreboard players operation #sc_build dl_tmp = #sc_resume dl_tmp
scoreboard players set #sc_resume dl_tmp 0
