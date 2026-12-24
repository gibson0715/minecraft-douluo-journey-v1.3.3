# V1.3.3 第三批：补全杀戮之都退出函数（与帮助/入场提示中的 /function douluo:shalu/leave 对齐）
execute if entity @s[tag=dl_shalu_fighting] run tag @s add dl_shalu_was_fighting
tag @s remove dl_shalu_fighting
execute if entity @s[tag=dl_shalu_was_fighting] if score #shalu_tier dl_arena_busy matches 1.. run function douluo:gameplay/shalu/arena_abort
tag @s remove dl_shalu_was_fighting
tag @s remove dl_shalu_entered
execute in minecraft:overworld run tp @s 1150 88 -2981 180 0
tellraw @s {"text":"血色渐散，你回到了杀戮之都入口小镇。","italic":false,"color":"aqua"}