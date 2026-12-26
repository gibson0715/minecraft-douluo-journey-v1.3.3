effect give @s minecraft:resistance 2 0 true
execute unless entity @e[type=!minecraft:player,tag=dl_sg_bosai] run function douluo:gameplay/seagod/stage_6_boss
execute if entity @e[type=!minecraft:player,tag=dl_sg_bosai] run scoreboard players add @s dl_seagod_t 1
execute if score @s dl_seagod_t matches 1..59 run title @s actionbar {"text":"一炷香 · 已坚持 ","color":"aqua","extra":[{"score":{"name":"@s","objective":"dl_seagod_t"},"color":"yellow"},{"text":" / 60 秒","color":"aqua"}]}
execute if score @s dl_seagod_t matches 20 run tellraw @s {"text":"波塞西：“能在海神之光下站稳，还算是有些资格。”","color":"aqua","italic":true}
execute if score @s dl_seagod_t matches 40 run tellraw @s {"text":"波塞西：“海神大人的传承者，绝不可止步于此！”","color":"aqua","italic":true}
execute if score @s dl_seagod_t matches 60.. run advancement grant @s only douluoui:journal/trial_19
execute if score @s dl_seagod_t matches 60.. run tag @s add dl_sync_journal
execute if score @s dl_seagod_t matches 60.. run function douluo:gameplay/seagod/pass
