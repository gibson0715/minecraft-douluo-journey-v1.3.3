tag @s remove dl_nofly
scoreboard players set @s dl_tm_fight 0
execute in minecraft:overworld run tp @s 1346.5 72.0 -1677.5 0 0
tellraw @s {"text":"机关纹路一闪，你回到了天斗城工坊街。","color":"gray","bold":false,"italic":false}
