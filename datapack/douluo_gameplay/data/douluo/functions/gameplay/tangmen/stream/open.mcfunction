# Called positioned in the target chunk. The cursor is frozen until advance or pause.
scoreboard players set #tm_ready dl_tmp 0
scoreboard players add #tm_wait dl_tmp 1
execute if score #tm_wait dl_tmp matches 200.. run function douluo:gameplay/tangmen/stream/pause
execute unless score #tm_build dl_tmp matches 1.. run return 0
execute if loaded ~ ~ ~ run scoreboard players set #tm_ready dl_tmp 1
execute if score #tm_ready dl_tmp matches 1 run return 0
# Never claim a live chunk. A failed add (including an existing force) grants no ownership.
execute if score #tm_asked dl_tmp matches 1 run return 0
scoreboard players set #tm_asked dl_tmp 1
execute store success score #tm_owned dl_tmp run forceload add ~ ~
