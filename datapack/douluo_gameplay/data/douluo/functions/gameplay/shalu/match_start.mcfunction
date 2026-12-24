tag @s remove dl_shalu_match_ok
execute if dimension douluo:slaughter_city unless score #shalu_tier dl_arena_busy matches 1.. unless entity @e[type=!minecraft:player,tag=dl_shalu_opp,distance=..160] run tag @s add dl_shalu_match_ok
execute unless entity @s[tag=dl_shalu_match_ok] unless dimension douluo:slaughter_city run tellraw @s {"text":"只有身处杀戮之都才能向司仪报名竞技场挑战。","italic":false,"color":"red"}
execute unless entity @s[tag=dl_shalu_match_ok] if dimension douluo:slaughter_city if score #shalu_tier dl_arena_busy matches 1.. run tellraw @s {"text":"上一场竞技场挑战还未结束，请先击败或等待清理当前对手。","italic":false,"color":"yellow"}
execute unless entity @s[tag=dl_shalu_match_ok] if dimension douluo:slaughter_city unless score #shalu_tier dl_arena_busy matches 1.. if entity @e[type=!minecraft:player,tag=dl_shalu_opp,distance=..160] run tellraw @s {"text":"场地内还有未清理的对手，请先击败它。","italic":false,"color":"yellow"}
execute if entity @s[tag=dl_shalu_match_ok] run function douluo:gameplay/shalu/match_spawn
tag @s remove dl_shalu_match_ok
