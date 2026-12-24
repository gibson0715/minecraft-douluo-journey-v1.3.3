execute unless score @s dl_story matches 10 run tellraw @s {"text":"现在还没有到听陈伯揭示真相的时候。","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 10 if entity @s[tag=dl_story_chenbo_heard] run function douluo:gameplay/storyline/status
execute if score @s dl_story matches 10 if entity @s[tag=!dl_story_chenbo_heard] run function douluo:gameplay/storyline/reveal_chenbo
