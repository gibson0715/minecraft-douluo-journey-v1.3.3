# One old strip per invocation. Only called after all legacy chunks are loaded.
scoreboard players add #sgStrip dl_tick 1
execute if score #sgStrip dl_tick matches 1 run fill -68 -20 -48 -61 -4 56 minecraft:air
execute if score #sgStrip dl_tick matches 2 run fill -60 -20 -48 -53 -4 56 minecraft:air
execute if score #sgStrip dl_tick matches 3 run fill -52 -20 -48 -45 -4 56 minecraft:air
execute if score #sgStrip dl_tick matches 4 run fill -44 -20 -48 -37 -4 56 minecraft:air
execute if score #sgStrip dl_tick matches 5 run fill -36 -20 -48 -29 -4 56 minecraft:air
execute if score #sgStrip dl_tick matches 6 run fill -28 -20 -48 -21 -4 56 minecraft:air
execute if score #sgStrip dl_tick matches 7 run fill -20 -20 -48 -13 -4 56 minecraft:air
execute if score #sgStrip dl_tick matches 8 run fill -12 -20 -48 -5 -4 56 minecraft:air
execute if score #sgStrip dl_tick matches 9 run fill -4 -20 -48 3 -4 56 minecraft:air
execute if score #sgStrip dl_tick matches 10 run fill 4 -20 -48 11 -4 56 minecraft:air
execute if score #sgStrip dl_tick matches 11 run fill 12 -20 -48 19 -4 56 minecraft:air
execute if score #sgStrip dl_tick matches 12 run fill 20 -20 -48 27 -4 56 minecraft:air
execute if score #sgStrip dl_tick matches 13 run fill 28 -20 -48 35 -4 56 minecraft:air
execute if score #sgStrip dl_tick matches 14 run fill 36 -20 -48 43 -4 56 minecraft:air
execute if score #sgStrip dl_tick matches 15 run fill 44 -20 -48 51 -4 56 minecraft:air
execute if score #sgStrip dl_tick matches 16 run fill 52 -20 -48 59 -4 56 minecraft:air
execute if score #sgStrip dl_tick matches 17 run fill 60 -20 -48 67 -4 56 minecraft:air
execute if score #sgStrip dl_tick matches 18 run fill 68 -20 -48 68 -4 56 minecraft:air
execute if score #sgStrip dl_tick matches 19 run fill -35 -3 14 10 15 24 minecraft:air
execute if score #sgStrip dl_tick matches 19.. run kill @e[type=!minecraft:player,tag=dl_sg_decor,distance=..95]
execute if score #sgStrip dl_tick matches 19.. run kill @e[type=!minecraft:player,tag=dl_sg_mob,distance=..95]
execute if score #sgStrip dl_tick matches 19.. run kill @e[type=minecraft:marker,tag=dl_sg_realm_built_v36,distance=..120]
execute if score #sgStrip dl_tick matches 19.. run data modify storage douluo:seagod done set value 1b
