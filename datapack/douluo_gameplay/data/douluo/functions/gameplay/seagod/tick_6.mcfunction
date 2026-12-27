# Only the Java trial actor attacks. An absent projection invalidates the survival timer.
execute unless entity @e[type=!minecraft:player,tag=dl_sg_bosai,distance=..41] run function douluo:gameplay/seagod/reset_attempt
execute unless entity @s[tag=dl_sg_active] run return 0
scoreboard players add @s dl_seagod_t 1
scoreboard players operation @s dl_seagod_p = @s dl_seagod_t
execute if score @s dl_seagod_p matches 1..59 run title @s actionbar {"text":"一炷香 · 已坚持 ","color":"aqua","extra":[{"score":{"name":"@s","objective":"dl_seagod_p"},"color":"yellow"},{"text":" / 60 秒","color":"aqua"}]}
execute if score @s dl_seagod_p matches 20 run tellraw @s {"text":"波塞西：\"能在海神之光下站稳，还算是有些资格。\"","color":"aqua","italic":true}
execute if score @s dl_seagod_p matches 40 run tellraw @s {"text":"波塞西：\"海神大人的传承者，绝不可止步于此！\"","color":"aqua","italic":true}
execute if score @s dl_seagod_t matches 60.. run advancement grant @s only douluoui:journal/trial_19
execute if score @s dl_seagod_t matches 60.. run tag @s add dl_sync_journal
execute if score @s dl_seagod_t matches 60.. run function douluo:gameplay/seagod/pass
