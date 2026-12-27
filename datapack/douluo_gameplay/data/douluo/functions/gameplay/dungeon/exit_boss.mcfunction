# 玩家主动离开 Boss 战场：只传送自己并移除参战标记；仍有队友留在战场时不重置 Boss
tag @s remove dl_in_arena
execute if score #arena dl_arena_boss matches 1 in minecraft:overworld run tp @s 1966 71 422 -65 0
execute if score #arena dl_arena_boss matches 2 in minecraft:overworld run tp @s 1966 71 422 -65 0
execute if score #arena dl_arena_boss matches 3 in minecraft:overworld run tp @s 2196 92 -3196 0 0
execute if score #arena dl_arena_boss matches 4 in minecraft:overworld run tp @s -2664 66 -354 0 0
execute if score #arena dl_arena_boss matches 5 in minecraft:overworld run tp @s 3578 72 1041 0 0
execute if score #arena dl_arena_boss matches 6 in minecraft:overworld run tp @s 3590 72 1041 0 0
execute if score #arena dl_arena_boss matches 7 in minecraft:overworld run tp @s 3584 72 1035 0 0
execute if score #arena dl_arena_boss matches 8 in minecraft:overworld run tp @s 595 84 -1698 0 0
execute if score #arena dl_arena_boss matches 9 in minecraft:overworld run tp @s 2934 82 -1896 0 0
execute if score #arena dl_arena_boss matches 10 in minecraft:overworld run tp @s -3850 118 232 0 0
execute if score #arena dl_arena_boss matches 11 in douluo:slaughter_city run tp @s 44 18 -1244 0 0
execute if score #arena dl_arena_boss matches 12 in minecraft:overworld run tp @s -487 68 664 0 0
execute if score #arena dl_arena_boss matches 13 in minecraft:overworld run tp @s 3584 101 896 180 0
execute unless score #arena dl_arena_boss matches 1..13 in minecraft:overworld run tp @s 1966 71 422 -65 0
tellraw @s {"text":"你已离开 Boss 战场（视为中途退出，本次不发放奖励）。","italic":false,"color":"yellow"}
execute if score #arena dl_arena_busy matches 1 positioned 0 0 0 unless entity @a[tag=dl_in_arena,distance=..60000] run function douluo:gameplay/boss/arena_reset