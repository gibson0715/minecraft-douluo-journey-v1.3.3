# Reserve one seat for the initiator. Fill only the seven nearest remaining seats.
scoreboard players add #arena dl_arena_round 1
tag @a remove dl_arena_lead
tag @s[type=minecraft:player,gamemode=!spectator] add dl_arena_lead
tag @s[type=minecraft:player,gamemode=!spectator] add dl_in_arena
tag @a[distance=..16,tag=!dl_in_arena,tag=!dl_in_dialog,tag=!dl_absorbing,tag=!dl_story_frozen,gamemode=!spectator,sort=nearest,limit=7] add dl_in_arena
execute as @a[distance=..16,tag=!dl_in_arena,tag=!dl_in_dialog,tag=!dl_absorbing,tag=!dl_story_frozen,gamemode=!spectator] run tellraw @s {"text":"战场最多容纳 8 人。本场名额已满，你仍留在原地。","color":"yellow","italic":false}
scoreboard players operation @a[tag=dl_in_arena] dl_arena_round = #arena dl_arena_round
