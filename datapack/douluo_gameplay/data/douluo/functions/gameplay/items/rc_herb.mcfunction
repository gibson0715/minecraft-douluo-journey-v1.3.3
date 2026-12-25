kill @e[type=minecraft:snowball,distance=..5,sort=nearest,limit=1]
execute unless score @s dl_awakened matches 1 run function douluo:gameplay/items/refund/common_fairy_herb
execute unless score @s dl_awakened matches 1 run tellraw @s {"text":"你尚未觉醒武魂，无法炼化仙草。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 run function douluo:gameplay/train/refresh
execute if score @s dl_awakened matches 1 if score @s dl_power >= @s dl_cap run function douluo:gameplay/items/refund/common_fairy_herb
execute if score @s dl_awakened matches 1 if score @s dl_power >= @s dl_cap run tellraw @s [{"text":"魂力已达当前等级上限 Lv.","italic":false,"color":"gold"},{"score":{"name":"@s","objective":"dl_cap"},"color":"yellow"},{"text":"，仙草药力无处可纳。","italic":false,"color":"gold"}]
execute if score @s dl_awakened matches 1 if score @s dl_power < @s dl_cap run function douluo:gameplay/items/use_fairy_herb