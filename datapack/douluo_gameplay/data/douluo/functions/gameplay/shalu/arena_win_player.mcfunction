tag @s remove dl_shalu_defeated
execute if score #shalu_tier dl_arena_busy matches 4..6 run scoreboard players set @s dl_shalu_ambush 0
# v132 方案丙·百胜之路：胜场按对手档位计分（初+1 / 中+5 / 高+10；地狱场主截杀 +15 / +20 / +25）
tag @s remove dl_shalu_fighting
execute if score #shalu_tier dl_arena_busy matches 1 run scoreboard players add @s dl_shalu_kills 1
execute if score #shalu_tier dl_arena_busy matches 2 run scoreboard players add @s dl_shalu_kills 5
execute if score #shalu_tier dl_arena_busy matches 3 run scoreboard players add @s dl_shalu_kills 10
execute if score #shalu_tier dl_arena_busy matches 4 run scoreboard players add @s dl_shalu_kills 15
execute if score #shalu_tier dl_arena_busy matches 5 run scoreboard players add @s dl_shalu_kills 20
execute if score #shalu_tier dl_arena_busy matches 6 run scoreboard players add @s dl_shalu_kills 25
tellraw @s [{"text":"◈ 竞技场胜利！当前胜场积分：","italic":false,"color":"gold","bold":true},{"score":{"name":"@s","objective":"dl_shalu_kills"},"color":"yellow"},{"text":" / 100（胜场积分，100 分解锁百胜·杀神）","italic":false,"color":"gray"}]
execute if score #shalu_tier dl_arena_busy matches 1 run function douluo:gameplay/shalu/reward_t1
execute if score #shalu_tier dl_arena_busy matches 2 run function douluo:gameplay/shalu/reward_t2
execute if score #shalu_tier dl_arena_busy matches 3 run function douluo:gameplay/shalu/reward_t3
execute if score #shalu_tier dl_arena_busy matches 4 run function douluo:gameplay/shalu/reward_amb1
execute if score #shalu_tier dl_arena_busy matches 5 run function douluo:gameplay/shalu/reward_amb2
execute if score #shalu_tier dl_arena_busy matches 6 run function douluo:gameplay/shalu/reward_amb3
