function douluo:gameplay/train/refresh
tag @s remove dl_herb_ok
execute if score @s dl_power < @s dl_cap run tag @s add dl_herb_ok
execute unless entity @s[tag=dl_herb_ok] run function douluo:gameplay/items/refund/common_fairy_herb
execute unless entity @s[tag=dl_herb_ok] if score @s dl_power matches 100.. run tellraw @s {"text":"[[DLN]]魂力已达 100 级神级极限，仙草药力无处可纳，已退回。","italic":false,"color":"gold"}
execute unless entity @s[tag=dl_herb_ok] if score @s dl_power matches ..99 if score @s dl_rings matches 9 run tellraw @s [{"text":"[[DLN]]已达当前等级上限 Lv.","italic":false,"color":"gold"},{"score":{"name":"@s","objective":"dl_cap"},"color":"yellow"},{"text":"（取得神位后可突破至 Lv.100），仙草药力无处可纳，已退回。","italic":false,"color":"gold"}]
execute unless entity @s[tag=dl_herb_ok] unless score @s dl_rings matches 9 run tellraw @s [{"text":"[[DLN]]已达当前等级上限 Lv.","italic":false,"color":"gold"},{"score":{"name":"@s","objective":"dl_power"},"color":"yellow"},{"text":" / ","italic":false,"color":"gray"},{"score":{"name":"@s","objective":"dl_cap"},"color":"gold"},{"text":"，需吸收下一魂环突破，仙草已退回。","italic":false,"color":"gold"}]
execute if entity @s[tag=dl_herb_ok] run function douluo:gameplay/train/gain_30
execute if entity @s[tag=dl_herb_ok] run effect give @s minecraft:absorption 30 2 true
execute if entity @s[tag=dl_herb_ok] run effect give @s minecraft:regeneration 8 1 true
execute if entity @s[tag=dl_herb_ok] run playsound douluo:ring_absorb master @s ~ ~ ~ 0.9 1.3
execute if entity @s[tag=dl_herb_ok] run particle minecraft:totem_of_undying ~ ~1 ~ 1.2 1.5 1.2 0.15 50
execute if entity @s[tag=dl_herb_ok] run tellraw @s [{"text":"[[DLN]]服下仙草·绮罗郁金香：修为 +30  →  Lv.","italic":false,"color":"light_purple"},{"score":{"name":"@s","objective":"dl_power"},"color":"yellow"},{"text":"，并获得护盾与再生。","italic":false,"color":"light_purple"}]
tag @s remove dl_herb_ok
