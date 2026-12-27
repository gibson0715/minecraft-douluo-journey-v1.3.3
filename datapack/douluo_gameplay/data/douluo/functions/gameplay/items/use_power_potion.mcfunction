function douluo:gameplay/train/refresh
tag @s remove dl_potion_ok
execute if score @s dl_power < @s dl_cap run tag @s add dl_potion_ok
execute unless entity @s[tag=dl_potion_ok] run function douluo:gameplay/items/refund/common_power_potion
execute unless entity @s[tag=dl_potion_ok] if score @s dl_power matches 100.. run tellraw @s {"text":"[[DLN]]魂力已达 100 级神级极限，药剂已退回。","italic":false,"color":"gold"}
execute unless entity @s[tag=dl_potion_ok] if score @s dl_power matches ..99 if score @s dl_rings matches 9 run tellraw @s [{"text":"[[DLN]]已达当前等级上限 Lv.","italic":false,"color":"gold"},{"score":{"name":"@s","objective":"dl_cap"},"color":"yellow"},{"text":"（取得神位后可突破至 Lv.100），药剂已退回。","italic":false,"color":"gold"}]
execute unless entity @s[tag=dl_potion_ok] unless score @s dl_rings matches 9 run tellraw @s [{"text":"[[DLN]]已达当前等级上限 Lv.","italic":false,"color":"gold"},{"score":{"name":"@s","objective":"dl_power"},"color":"yellow"},{"text":" / ","italic":false,"color":"gray"},{"score":{"name":"@s","objective":"dl_cap"},"color":"gold"},{"text":"，需吸收下一魂环突破，药剂已退回。","italic":false,"color":"gold"}]
execute if entity @s[tag=dl_potion_ok] run function douluo:gameplay/train/gain_10
execute if entity @s[tag=dl_potion_ok] run playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
execute if entity @s[tag=dl_potion_ok] run particle minecraft:enchant ~ ~1 ~ 0.6 0.8 0.6 0.8 25
execute if entity @s[tag=dl_potion_ok] run tellraw @s [{"text":"[[DLN]]饮下魂力药剂：修为 +10  →  Lv.","italic":false,"color":"aqua"},{"score":{"name":"@s","objective":"dl_power"},"color":"yellow"},{"text":"  修为 ","italic":false,"color":"gray"},{"score":{"name":"@s","objective":"dl_exp"},"color":"green"},{"text":"/","italic":false,"color":"gray"},{"score":{"name":"@s","objective":"dl_exp_need"},"color":"green"},{"text":"  上限 ","italic":false,"color":"gray"},{"score":{"name":"@s","objective":"dl_cap"},"color":"gold"}]
tag @s remove dl_potion_ok
