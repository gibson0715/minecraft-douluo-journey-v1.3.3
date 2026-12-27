tag @s remove dl_cult_ok
function douluo:gameplay/train/refresh
execute if score @s dl_power < @s dl_cap run tag @s add dl_cult_ok
execute unless entity @s[tag=dl_cult_ok] if score @s dl_power matches 100.. run tellraw @s {"text":"[[DLN]]你的魂力已达 100 级神级极限，无需再修炼。","italic":false,"color":"gold"}
execute unless entity @s[tag=dl_cult_ok] if score @s dl_power matches ..99 if score @s dl_rings matches 9 run tellraw @s [{"text":"[[DLN]]已达当前等级上限 Lv.","italic":false,"color":"gold"},{"score":{"name":"@s","objective":"dl_cap"},"color":"yellow"},{"text":"（取得神位后可突破至 Lv.100），无需再修炼。","italic":false,"color":"gold"}]
execute unless entity @s[tag=dl_cult_ok] unless score @s dl_rings matches 9 run tellraw @s [{"text":"[[DLN]]已达当前等级上限 Lv.","italic":false,"color":"gold"},{"score":{"name":"@s","objective":"dl_power"},"color":"yellow"},{"text":" / ","italic":false,"color":"gray"},{"score":{"name":"@s","objective":"dl_cap"},"color":"gold"},{"text":"，请吸收下一魂环突破上限！","italic":false,"color":"gold"}]
execute if entity @s[tag=dl_cult_ok] run scoreboard players set @s dl_cd_meditate 80
execute if entity @s[tag=dl_cult_ok] if entity @s[tag=dl_xuantian] run scoreboard players set @s dl_cd_meditate 40
execute if entity @s[tag=dl_cult_ok] unless entity @s[tag=dl_xuantian] run scoreboard players set #gain dl_tmp2 3
execute if entity @s[tag=dl_cult_ok] if entity @s[tag=dl_xuantian] run scoreboard players set #gain dl_tmp2 15
execute if entity @s[tag=dl_cult_ok] run function douluo:gameplay/train/gain
execute if entity @s[tag=dl_cult_ok] run advancement grant @s only douluo:gameplay/meditate_first
execute if entity @s[tag=dl_cult_ok] run playsound minecraft:block.beacon.power_select player @s ~ ~ ~ 0.5 1.5
execute if entity @s[tag=dl_cult_ok] if entity @s[tag=dl_xuantian] run playsound douluo:true_body player @s ~ ~ ~ 0.25 1.55
execute if entity @s[tag=dl_cult_ok] run particle minecraft:enchant ~ ~1 ~ 0.6 0.8 0.6 0.6 20
execute if entity @s[tag=dl_cult_ok] run function douluo:gameplay/level/check
execute if entity @s[tag=dl_cult_ok] unless entity @s[tag=dl_xuantian] run tellraw @s [{"text":"[[DLN]]盘膝修炼：修为 +3  →  Lv.","italic":false,"color":"aqua"},{"score":{"name":"@s","objective":"dl_power"},"color":"yellow"},{"text":"  修为 ","italic":false,"color":"gray"},{"score":{"name":"@s","objective":"dl_exp"},"color":"green"},{"text":"/","italic":false,"color":"gray"},{"score":{"name":"@s","objective":"dl_exp_need"},"color":"green"},{"text":"  上限 ","italic":false,"color":"gray"},{"score":{"name":"@s","objective":"dl_cap"},"color":"gold"}]
execute if entity @s[tag=dl_cult_ok] if entity @s[tag=dl_xuantian] run tellraw @s [{"text":"[[DLN]]玄天功运转：修为 +15  →  Lv.","italic":false,"color":"light_purple"},{"score":{"name":"@s","objective":"dl_power"},"color":"yellow"},{"text":"  修为 ","italic":false,"color":"gray"},{"score":{"name":"@s","objective":"dl_exp"},"color":"green"},{"text":"/","italic":false,"color":"gray"},{"score":{"name":"@s","objective":"dl_exp_need"},"color":"green"},{"text":"  上限 ","italic":false,"color":"gray"},{"score":{"name":"@s","objective":"dl_cap"},"color":"gold"}]
tag @s remove dl_cult_ok
