# Chunk -1, -1 · 6/16. Check the live chunk before every slice.
function douluo:gameplay/storyline/scarlet/stream/open
execute unless score #sc_ready dl_tmp matches 1 run return 0
execute if score #sc_slice dl_tmp matches 0 if block -16 -15 -16 minecraft:redstone_lamp if block -1 -21 -1 minecraft:crying_obsidian if block -2 -21 -16 minecraft:red_nether_bricks if block -16 -21 -2 minecraft:red_nether_bricks run scoreboard players set #sc_slice dl_tmp 1
execute if score #sc_slice dl_tmp matches 0 run function douluo:gameplay/storyline/scarlet/blocks/c006_0
execute unless score #sc_slice dl_tmp matches 1 run return 0
execute if block -16 -15 -16 minecraft:air run scoreboard players set #sc_slice dl_tmp 0
execute if block -1 -21 -1 minecraft:polished_blackstone run scoreboard players set #sc_slice dl_tmp 0
execute if block -2 -21 -16 minecraft:polished_blackstone run scoreboard players set #sc_slice dl_tmp 0
execute if block -16 -21 -2 minecraft:polished_blackstone run scoreboard players set #sc_slice dl_tmp 0
execute if score #sc_slice dl_tmp matches 0 run return 0
function douluo:gameplay/storyline/scarlet/stream/advance
