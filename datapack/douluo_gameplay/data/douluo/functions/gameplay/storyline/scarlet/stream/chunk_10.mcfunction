# Chunk -1, 0 · 10/16. Check the live chunk before every slice.
function douluo:gameplay/storyline/scarlet/stream/open
execute unless score #sc_ready dl_tmp matches 1 run return 0
execute if score #sc_slice dl_tmp matches 0 if block -16 -21 0 minecraft:red_nether_bricks if block -1 -21 15 minecraft:red_nether_bricks if block -1 -20 0 minecraft:polished_blackstone_bricks if block -8 -21 2 minecraft:red_nether_bricks run scoreboard players set #sc_slice dl_tmp 1
execute if score #sc_slice dl_tmp matches 0 run function douluo:gameplay/storyline/scarlet/blocks/c010_0
execute unless score #sc_slice dl_tmp matches 1 run return 0
execute if block -16 -21 0 minecraft:polished_blackstone run scoreboard players set #sc_slice dl_tmp 0
execute if block -1 -21 15 minecraft:polished_blackstone run scoreboard players set #sc_slice dl_tmp 0
execute if block -1 -20 0 minecraft:air run scoreboard players set #sc_slice dl_tmp 0
execute if block -8 -21 2 minecraft:polished_blackstone run scoreboard players set #sc_slice dl_tmp 0
execute if score #sc_slice dl_tmp matches 0 run return 0
function douluo:gameplay/storyline/scarlet/stream/advance
