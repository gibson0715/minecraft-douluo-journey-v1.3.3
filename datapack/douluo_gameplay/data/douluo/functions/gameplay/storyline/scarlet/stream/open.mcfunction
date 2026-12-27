# Called positioned in the target chunk. The cursor is frozen until advance or pause.
scoreboard players set #sc_ready dl_tmp 0
scoreboard players add #sc_wait dl_tmp 1
execute if score #sc_wait dl_tmp matches 200.. run function douluo:gameplay/storyline/scarlet/stream/pause
execute unless score #sc_build dl_tmp matches 1.. run return 0
execute if loaded ~ ~ ~ run scoreboard players set #sc_ready dl_tmp 1
execute if score #sc_ready dl_tmp matches 1 run return 0
# Never claim a live chunk. A failed add (including an existing force) grants no ownership.
execute if score #sc_asked dl_tmp matches 1 run return 0
scoreboard players set #sc_asked dl_tmp 1
execute store success score #sc_owned dl_tmp run forceload add ~ ~
