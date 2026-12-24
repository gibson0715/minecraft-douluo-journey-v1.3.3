execute if score @s dl_story matches 13 run tellraw @s {"text":"你离开了腥红祭坛。终章进度已保留，回到影七处可再次进入。","color":"yellow","italic":false}
tag @s remove dl_story_boss_fight
execute at @s run kill @e[type=!minecraft:player,tag=dl_story_boss,distance=..120]
execute at @s run kill @e[type=!minecraft:player,tag=dl_story_boss_model,distance=..120]
execute at @s run kill @e[type=!minecraft:player,tag=dl_story_tentacle,distance=..120]
execute in douluo:slaughter_city run tp @s -243.5 40 259.5 180 0
