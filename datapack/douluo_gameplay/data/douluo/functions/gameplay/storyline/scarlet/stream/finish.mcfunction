scoreboard players set #sc_verified dl_tmp 1
scoreboard players set #sc_build dl_tmp 0
# A player who disconnected during an earlier job must not be pulled in on the next run.
execute as @a[tag=dl_sc_wait] at @s if score @s dl_sc_gate = #sc_job dl_tmp run function douluo:gameplay/storyline/scarlet/stream/join
function douluo:gameplay/storyline/scarlet/stream/clear
