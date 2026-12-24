# V1.3.1 Boss 竞技场斗兽场围墙（半径 75 / 高 60：y=26..85）分帧构建启动
# v1303 修复只建一半：先按方块坐标 -96 -96 至 95 95 强制加载整圈区块（区块 -6..5），等待 40 tick 区块加载完成后再分帧填充
scoreboard players set #awall dl_tmp 1
scoreboard players set #awall_wait dl_tmp 40
execute in douluo:boss_arena run forceload add -96 -96 95 95
