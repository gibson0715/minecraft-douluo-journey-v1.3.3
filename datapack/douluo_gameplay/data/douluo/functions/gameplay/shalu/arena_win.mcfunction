execute at @e[type=minecraft:marker,tag=dl_shalu_anchor,limit=1] as @a[tag=dl_shalu_fighting,distance=..80] run function douluo:gameplay/shalu/arena_win_player
kill @e[type=minecraft:item_display,tag=dl_shalu_opp_model]
kill @e[type=!minecraft:player,tag=dl_shalu_opp]
kill @e[type=minecraft:marker,tag=dl_shalu_anchor]
scoreboard players set #shalu_tier dl_arena_busy 0
