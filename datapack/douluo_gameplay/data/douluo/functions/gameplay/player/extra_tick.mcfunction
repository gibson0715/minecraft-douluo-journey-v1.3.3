function douluo:gameplay/pvp/check
execute if score #tick dl_tick matches 1 run function douluo:gameplay/story/scan
execute if score #tick dl_tick matches 6 run function douluo:gameplay/story/scan
execute if score #tick dl_tick matches 11 run function douluo:gameplay/story/scan
execute if score #tick dl_tick matches 16 run function douluo:gameplay/story/scan
execute unless dimension douluo:boss_arena if entity @s[tag=dl_in_arena] run function douluo:gameplay/boss/arena_left_player
execute unless dimension douluo:slaughter_city if entity @s[tag=dl_shalu_fighting] run tag @s remove dl_shalu_fighting
