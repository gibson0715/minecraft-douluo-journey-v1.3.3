# Chunk -2, 1 · 12/16. Check the live chunk before every slice.
function douluo:gameplay/storyline/scarlet/stream/open
execute unless score #sc_ready dl_tmp matches 1 run return 0
execute if score #sc_slice dl_tmp matches 0 if block -22 -21 16 minecraft:polished_blackstone_bricks if block -17 -21 22 minecraft:polished_blackstone_bricks if block -17 -21 16 minecraft:polished_blackstone_bricks if block -20 -21 19 minecraft:polished_blackstone_bricks run scoreboard players set #sc_slice dl_tmp 1
execute if score #sc_slice dl_tmp matches 0 run function douluo:gameplay/storyline/scarlet/blocks/c012_0
execute unless score #sc_slice dl_tmp matches 1 run return 0
execute if block -22 -21 16 minecraft:polished_blackstone run scoreboard players set #sc_slice dl_tmp 0
execute if block -17 -21 22 minecraft:polished_blackstone run scoreboard players set #sc_slice dl_tmp 0
execute if block -17 -21 16 minecraft:polished_blackstone run scoreboard players set #sc_slice dl_tmp 0
execute if block -20 -21 19 minecraft:polished_blackstone run scoreboard players set #sc_slice dl_tmp 0
execute if score #sc_slice dl_tmp matches 0 run return 0
function douluo:gameplay/storyline/scarlet/stream/advance
