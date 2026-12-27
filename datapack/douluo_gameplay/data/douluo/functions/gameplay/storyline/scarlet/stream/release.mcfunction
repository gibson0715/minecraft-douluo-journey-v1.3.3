# This runs at the same chunk position as open, before the cursor changes.
execute if score #sc_owned dl_tmp matches 1 run forceload remove ~ ~
scoreboard players set #sc_owned dl_tmp 0
scoreboard players set #sc_asked dl_tmp 0
scoreboard players set #sc_wait dl_tmp 0
scoreboard players set #sc_slice dl_tmp 0
