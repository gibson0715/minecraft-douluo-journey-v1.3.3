function douluo:gameplay/pvp/check
# 性能：附近剧情 NPC 扫描降为 2 次/秒；右键 use_story 仍会立即重新扫描，交互不受影响
execute if score #tick dl_tick matches 1 run function douluo:gameplay/story/scan
execute if score #tick dl_tick matches 11 run function douluo:gameplay/story/scan
execute unless dimension douluo:boss_arena if entity @s[tag=dl_in_arena] run function douluo:gameplay/boss/arena_left_player
execute unless dimension douluo:slaughter_city if entity @s[tag=dl_shalu_fighting] run tag @s remove dl_shalu_fighting
execute unless dimension douluo:scarlet_altar if entity @s[tag=dl_story_boss_fight] run tag @s remove dl_story_boss_fight
