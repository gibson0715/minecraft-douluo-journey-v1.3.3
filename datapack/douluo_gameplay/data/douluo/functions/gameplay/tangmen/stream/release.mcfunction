# This runs at the same chunk position as open, before the cursor changes.
execute if score #tm_owned dl_tmp matches 1 run forceload remove ~ ~
scoreboard players set #tm_owned dl_tmp 0
scoreboard players set #tm_asked dl_tmp 0
scoreboard players set #tm_wait dl_tmp 0
scoreboard players set #tm_slice dl_tmp 0
