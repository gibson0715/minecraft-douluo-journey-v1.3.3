tag @s add dl_story_lake_clues_done
scoreboard players set @s dl_story_clue 0
playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.7 1.2
title @s actionbar {"text":"湖畔三处线索已查清 · 回石伯处接取三处营地清剿","color":"gold"}
tellraw @s {"text":"【星斗湖】灰烬、黑布、车辙都指向湖畔三处蚀魂营地。回到守林人·石伯处商议清剿。","color":"yellow","bold":false,"italic":false}
