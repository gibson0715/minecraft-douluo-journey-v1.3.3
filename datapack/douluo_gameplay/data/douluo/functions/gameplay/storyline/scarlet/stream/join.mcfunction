# Revalidate the caller immediately before transfer. Legacy callers may join from farther away.
execute unless score @s dl_story matches 12..13 run return 0
execute if entity @s[tag=dl_story_boss_fight] run return 0
execute if entity @s[nbt={Health:0.0f}] run return 0
execute if entity @s[tag=dl_sc_city] unless dimension douluo:slaughter_city run return 0
execute if entity @s[tag=dl_sc_near] positioned -244 40 257 unless entity @s[distance=..24] run return 0
execute in douluo:scarlet_altar run tp @s 0.5 -20 14.5 180 0
execute at @s unless dimension douluo:scarlet_altar run return 0
tag @s remove dl_scarlet_defeated
tag @s add dl_story_boss_fight
scoreboard players set @s dl_story 13
execute as @s at @s unless entity @e[tag=dl_story_boss,distance=..120] run function douluo:gameplay/storyline/scarlet/spawn_boss
