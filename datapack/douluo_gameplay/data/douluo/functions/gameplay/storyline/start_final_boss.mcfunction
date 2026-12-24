execute unless score @s dl_story matches 12 run tellraw @s {"text":"现在还没有到与夜溟决战的时刻。","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 12 if entity @e[type=!minecraft:player,tag=dl_story_boss,distance=..120] run tellraw @s {"text":"蚀魂化身已经出现在黑市深处，先解决它。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 12 unless entity @e[type=!minecraft:player,tag=dl_story_boss,distance=..120] run function douluo:gameplay/storyline/spawn_final_boss
