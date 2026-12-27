execute in douluo:slaughter_city positioned 0.5 40 8.5 if score #shalu_tier dl_arena_busy matches 1.. if entity @e[type=minecraft:marker,tag=dl_shalu_anchor,distance=..16] if entity @e[type=minecraft:player,tag=dl_shalu_fighting,tag=dl_shalu_defeated,distance=..80] run function douluo:gameplay/shalu/arena_win
execute in douluo:slaughter_city positioned 0.5 40 8.5 if score #shalu_tier dl_arena_busy matches 1.. unless entity @e[type=minecraft:player,tag=dl_shalu_fighting,distance=..80] run function douluo:gameplay/shalu/arena_abort
execute in douluo:slaughter_city positioned 0.5 40 8.5 if score #shalu_tier dl_arena_busy matches 1.. unless entity @e[tag=dl_shalu_opp,distance=..160] run function douluo:gameplay/shalu/arena_abort
tag @a[tag=dl_shalu_defeated] remove dl_shalu_defeated
