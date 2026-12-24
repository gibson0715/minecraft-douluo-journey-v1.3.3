tag @s remove dl_arena_ok
execute if score @s dl_awakened matches 1 if score @s dl_power matches 80.. if entity @s[tag=dl_hundred] unless score #arena dl_arena_busy matches 1 run tag @s add dl_arena_ok
execute unless score @s dl_awakened matches 1 run tellraw @s {"text":"你尚未觉醒武魂，无法发起 Boss 挑战。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 if score @s dl_power matches ..79 run tellraw @s {"text":"挑战『唐晨』需要魂力达到 80 级，先提升修为并吸收魂环吧。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 unless entity @s[tag=dl_hundred] run tellraw @s {"text":"唐晨只接受杀戮之都百胜者的挑战：请先在地狱杀戮场累计 100 场胜利。","italic":false,"color":"dark_red"}
execute if score #arena dl_arena_busy matches 1 if score @s dl_awakened matches 1 if score @s dl_power matches 80.. run tellraw @s {"text":"另一场 Boss 挑战正在进行，请稍候片刻再发起。","italic":false,"color":"yellow"}
execute if entity @s[tag=dl_arena_ok] run function douluo:gameplay/boss/arena_enter_tang_chen
tag @s remove dl_arena_ok
