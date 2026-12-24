# 三地标完整且地形版本为 2（V1.3.0 60 格高墙版）→ 跳过；否则在未处于分帧构建(#tm_build=1..)时分帧重建
# FTB 任务「唐门秘境」进度：进入唐门秘境即授予（已授予则不再执行）
execute unless entity @s[advancements={douluo:gameplay/tangmen/enter=true}] run advancement grant @s only douluo:gameplay/tangmen/enter
scoreboard players set #tm_ok dl_tmp 0
scoreboard players set #tm_chk dl_tmp 0
execute if block 0 -17 0 minecraft:polished_andesite run scoreboard players add #tm_chk dl_tmp 1
execute if block -56 -17 -56 minecraft:polished_blackstone_bricks run scoreboard players add #tm_chk dl_tmp 1
execute if block 56 -17 56 minecraft:sea_lantern run scoreboard players add #tm_chk dl_tmp 1
# v1.3.1：已确认完整建造过（#tm_built=1 且版本=2）时，不再依赖远处区块是否加载的方块探测，直接判定完成，避免误触发重建
execute if score #tm_ver dl_tmp matches 2 if score #tm_built dl_tm_built matches 1 run scoreboard players set #tm_chk dl_tmp 3
execute if score #tm_chk dl_tmp matches 3 if score #tm_ver dl_tmp matches 2 run scoreboard players set #tm_ok dl_tmp 1
execute unless score #tm_ok dl_tmp matches 1 unless score #tm_build dl_tmp matches 1.. run function douluo:gameplay/tangmen/build_all
