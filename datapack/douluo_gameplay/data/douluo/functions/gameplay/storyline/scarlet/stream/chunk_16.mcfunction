# Chunk 0, 0 · 16/16. Check the live chunk before every slice.
function douluo:gameplay/storyline/scarlet/stream/open
execute unless score #sc_ready dl_tmp matches 1 run return 0
execute if score #sc_slice dl_tmp matches 0 if block 0 -20 0 minecraft:redstone_lamp if block 15 -21 2 minecraft:red_nether_bricks if block 2 -21 15 minecraft:red_nether_bricks if block 7 -21 2 minecraft:red_nether_bricks run scoreboard players set #sc_slice dl_tmp 1
execute if score #sc_slice dl_tmp matches 0 run function douluo:gameplay/storyline/scarlet/blocks/c016_0
execute unless score #sc_slice dl_tmp matches 1 run return 0
execute if block 0 -20 0 minecraft:air run scoreboard players set #sc_slice dl_tmp 0
execute if block 15 -21 2 minecraft:polished_blackstone run scoreboard players set #sc_slice dl_tmp 0
execute if block 2 -21 15 minecraft:polished_blackstone run scoreboard players set #sc_slice dl_tmp 0
execute if block 7 -21 2 minecraft:polished_blackstone run scoreboard players set #sc_slice dl_tmp 0
execute if score #sc_slice dl_tmp matches 0 run return 0
execute positioned 0.5 -20 0.5 unless entity @e[type=minecraft:marker,tag=scarlet_altar_built,distance=..0.6] run summon minecraft:marker 0.5 -20 0.5 {Tags:["scarlet_altar_built"]}
function douluo:gameplay/storyline/scarlet/stream/advance
