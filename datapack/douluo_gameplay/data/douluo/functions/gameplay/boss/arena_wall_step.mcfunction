# V1.3.1 竞技场围墙分帧驱动：等待区块加载后每 tick 执行一段 cNNN；完成后移除 forceload 并置完成标记
execute if score #awall dl_tmp matches 1 run function douluo:gameplay/boss/arena_wall/c001
execute if score #awall dl_tmp matches 2 run function douluo:gameplay/boss/arena_wall/c002
execute if score #awall dl_tmp matches 3 run function douluo:gameplay/boss/arena_wall/c003
execute if score #awall dl_tmp matches 4 run function douluo:gameplay/boss/arena_wall/c004
execute if score #awall dl_tmp matches 5 run function douluo:gameplay/boss/arena_wall/c005
execute if score #awall dl_tmp matches 6 run function douluo:gameplay/boss/arena_wall/c006
execute if score #awall dl_tmp matches 7 run function douluo:gameplay/boss/arena_wall/c007
execute if score #awall dl_tmp matches 8 run function douluo:gameplay/boss/arena_wall/c008
execute if score #awall dl_tmp matches 9 run function douluo:gameplay/boss/arena_wall/c009
execute if score #awall dl_tmp matches 10 run function douluo:gameplay/boss/arena_wall/c010
execute if score #awall dl_tmp matches 11 run function douluo:gameplay/boss/arena_wall/c011
execute if score #awall dl_tmp matches 12 run function douluo:gameplay/boss/arena_wall/c012
execute if score #awall dl_tmp matches 13 run function douluo:gameplay/boss/arena_wall/c013
execute if score #awall dl_tmp matches 14 run function douluo:gameplay/boss/arena_wall/c014
execute if score #awall dl_tmp matches 15 run function douluo:gameplay/boss/arena_wall/c015
execute if score #awall dl_tmp matches 16 run function douluo:gameplay/boss/arena_wall/c016
execute if score #awall dl_tmp matches 17 run function douluo:gameplay/boss/arena_wall/c017
execute if score #awall dl_tmp matches 18 run function douluo:gameplay/boss/arena_wall/c018
execute if score #awall dl_tmp matches 19 run function douluo:gameplay/boss/arena_wall/c019
execute if score #awall dl_tmp matches 20 run function douluo:gameplay/boss/arena_wall/c020
execute if score #awall dl_tmp matches 21 run function douluo:gameplay/boss/arena_wall/c021
execute if score #awall dl_tmp matches 22 run function douluo:gameplay/boss/arena_wall/c022
execute if score #awall dl_tmp matches 23 run function douluo:gameplay/boss/arena_wall/c023
execute if score #awall dl_tmp matches 24 run function douluo:gameplay/boss/arena_wall/c024
execute if score #awall dl_tmp matches 25 run function douluo:gameplay/boss/arena_wall/c025
execute if score #awall dl_tmp matches 26 run function douluo:gameplay/boss/arena_wall/c026
execute if score #awall dl_tmp matches 27 run function douluo:gameplay/boss/arena_wall/c027
execute if score #awall dl_tmp matches 28 run function douluo:gameplay/boss/arena_wall/c028
execute if score #awall dl_tmp matches 29 run function douluo:gameplay/boss/arena_wall/c029
execute if score #awall dl_tmp matches 30 run function douluo:gameplay/boss/arena_wall/c030
execute if score #awall dl_tmp matches 31 run function douluo:gameplay/boss/arena_wall/c031
execute if score #awall dl_tmp matches 32 run function douluo:gameplay/boss/arena_wall/c032
execute if score #awall dl_tmp matches 1.. run scoreboard players add #awall dl_tmp 1
execute if score #awall dl_tmp matches 33.. in douluo:boss_arena run forceload remove -96 -96 95 95
execute if score #awall dl_tmp matches 33.. in douluo:boss_arena run forceload remove -16 -16 32 32
execute if score #awall dl_tmp matches 33.. in douluo:boss_arena run forceload add -6 -6 6 6
execute if score #awall dl_tmp matches 33.. run scoreboard players set #awall_done dl_tmp 1
execute if score #awall dl_tmp matches 33.. run scoreboard players set #awall dl_tmp 0
