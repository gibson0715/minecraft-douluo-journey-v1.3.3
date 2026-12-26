effect give @s minecraft:resistance 2 0 true
execute unless entity @e[type=!minecraft:player,tag=dl_sg_bosai] run function douluo:gameplay/seagod/stage_6_boss
execute if entity @e[type=!minecraft:player,tag=dl_sg_bosai] run scoreboard players add @s dl_seagod_t 1
scoreboard players operation @s dl_seagod_p = @s dl_seagod_t
execute if score @s dl_seagod_p matches 1..59 run title @s actionbar {"text":"一炷香 · 已坚持 ","color":"aqua","extra":[{"score":{"name":"@s","objective":"dl_seagod_p"},"color":"yellow"},{"text":" / 60 秒","color":"aqua"}]}
execute if score @s dl_seagod_p matches 20 at @s unless entity @e[type=minecraft:marker,tag=dl_sg_t6_pillar1,distance=..5] unless entity @e[type=minecraft:marker,tag=dl_sg_t6_pillar2,distance=..5] unless entity @e[type=minecraft:marker,tag=dl_sg_t6_pillar3,distance=..5] unless entity @e[type=minecraft:marker,tag=dl_sg_t6_pillar4,distance=..5] run damage @s 6 minecraft:magic
execute if score @s dl_seagod_p matches 20 at @s if entity @e[type=minecraft:marker,tag=dl_sg_t6_pillar1,distance=..5] run title @s actionbar {"text":"圣柱余晖挡下了第一波潮汐合击！","color":"aqua"}
execute if score @s dl_seagod_p matches 20 at @s if entity @e[type=minecraft:marker,tag=dl_sg_t6_pillar2,distance=..5] run title @s actionbar {"text":"圣柱余晖挡下了第一波潮汐合击！","color":"aqua"}
execute if score @s dl_seagod_p matches 20 at @s if entity @e[type=minecraft:marker,tag=dl_sg_t6_pillar3,distance=..5] run title @s actionbar {"text":"圣柱余晖挡下了第一波潮汐合击！","color":"aqua"}
execute if score @s dl_seagod_p matches 20 at @s if entity @e[type=minecraft:marker,tag=dl_sg_t6_pillar4,distance=..5] run title @s actionbar {"text":"圣柱余晖挡下了第一波潮汐合击！","color":"aqua"}
execute if score @s dl_seagod_p matches 20 run tellraw @s {"text":"波塞西：\"能在海神之光下站稳，还算是有些资格。\"","color":"aqua","italic":true}
execute if score @s dl_seagod_p matches 40 at @s unless entity @e[type=minecraft:marker,tag=dl_sg_t6_pillar1,distance=..5] unless entity @e[type=minecraft:marker,tag=dl_sg_t6_pillar2,distance=..5] unless entity @e[type=minecraft:marker,tag=dl_sg_t6_pillar3,distance=..5] unless entity @e[type=minecraft:marker,tag=dl_sg_t6_pillar4,distance=..5] run damage @s 8 minecraft:magic
execute if score @s dl_seagod_p matches 40 at @s if entity @e[type=minecraft:marker,tag=dl_sg_t6_pillar1,distance=..5] run title @s actionbar {"text":"圣柱余晖挡下了第二波潮汐合击！","color":"aqua"}
execute if score @s dl_seagod_p matches 40 at @s if entity @e[type=minecraft:marker,tag=dl_sg_t6_pillar2,distance=..5] run title @s actionbar {"text":"圣柱余晖挡下了第二波潮汐合击！","color":"aqua"}
execute if score @s dl_seagod_p matches 40 at @s if entity @e[type=minecraft:marker,tag=dl_sg_t6_pillar3,distance=..5] run title @s actionbar {"text":"圣柱余晖挡下了第二波潮汐合击！","color":"aqua"}
execute if score @s dl_seagod_p matches 40 at @s if entity @e[type=minecraft:marker,tag=dl_sg_t6_pillar4,distance=..5] run title @s actionbar {"text":"圣柱余晖挡下了第二波潮汐合击！","color":"aqua"}
execute if score @s dl_seagod_p matches 40 run tellraw @s {"text":"波塞西：\"海神大人的传承者，绝不可止步于此！\"","color":"aqua","italic":true}
execute if score @s dl_seagod_t matches 60.. run advancement grant @s only douluoui:journal/trial_19
execute if score @s dl_seagod_t matches 60.. run tag @s add dl_sync_journal
execute if score @s dl_seagod_t matches 60.. run function douluo:gameplay/seagod/pass
