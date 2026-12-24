# 用中心方块判定是否已建；先 forceload 该区块，避免跨维度未加载区块时 block 判定失效导致漏建
execute in douluo:scarlet_altar run forceload add 0 0
execute in douluo:scarlet_altar positioned 0 -21 0 unless block 0 -20 0 minecraft:redstone_lamp run function douluo:gameplay/storyline/scarlet/build_arena
execute in douluo:scarlet_altar run forceload remove 0 0