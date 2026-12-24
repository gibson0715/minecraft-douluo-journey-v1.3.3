tag @s remove dl_arena_ok
execute if score @s dl_awakened matches 1 if score @s dl_power matches 90.. unless score #arena dl_arena_busy matches 1 run tag @s add dl_arena_ok
execute unless score @s dl_awakened matches 1 run tellraw @s {"text":"你尚未觉醒武魂，无法发起 Boss 挑战。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 if score @s dl_power matches ..89 run tellraw @s {"text":"挑战『深海魔鲸王』需要魂力达到 90 级，先提升修为并吸收魂环吧。","italic":false,"color":"red"}
execute if score #arena dl_arena_busy matches 1 if score @s dl_awakened matches 1 if score @s dl_power matches 90.. run tellraw @s {"text":"另一场 Boss 挑战正在进行，请稍候片刻再发起。","italic":false,"color":"yellow"}
execute if entity @s[tag=dl_arena_ok] run function douluo:gameplay/boss/arena_enter_deep_sea_whale
tag @s remove dl_arena_ok
