# Chunk -2, 0 · 9/16. Check the live chunk before every slice.
function douluo:gameplay/storyline/scarlet/stream/open
execute unless score #sc_ready dl_tmp matches 1 run return 0
execute if score #sc_slice dl_tmp matches 0 if block -28 -21 0 minecraft:polished_blackstone_bricks if block -17 -21 15 minecraft:polished_blackstone_bricks if block -17 -21 2 minecraft:red_nether_bricks if block -26 -21 10 minecraft:polished_blackstone_bricks run scoreboard players set #sc_slice dl_tmp 1
execute if score #sc_slice dl_tmp matches 0 run function douluo:gameplay/storyline/scarlet/blocks/c009_0
execute unless score #sc_slice dl_tmp matches 1 run return 0
execute if block -28 -21 0 minecraft:polished_blackstone run scoreboard players set #sc_slice dl_tmp 0
execute if block -17 -21 15 minecraft:polished_blackstone run scoreboard players set #sc_slice dl_tmp 0
execute if block -17 -21 2 minecraft:polished_blackstone run scoreboard players set #sc_slice dl_tmp 0
execute if block -26 -21 10 minecraft:polished_blackstone run scoreboard players set #sc_slice dl_tmp 0
execute if score #sc_slice dl_tmp matches 0 run return 0
function douluo:gameplay/storyline/scarlet/stream/advance
