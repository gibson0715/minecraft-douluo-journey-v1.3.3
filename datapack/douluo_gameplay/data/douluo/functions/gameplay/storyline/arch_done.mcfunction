tag @s remove dl_story_archive_hunt
tag @s add dl_story_archive_done
scoreboard players set @s dl_story_clue 0
playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.8 1.1
title @s actionbar {"text":"档案守卫已清除 · 将三卷卷宗交给沈墨","color":"gold"}
tellraw @s {"text":"【第四章·档案库】守卫已被击退。带着三卷蚀魂卷宗去见档案官·沈墨。","color":"yellow","bold":false,"italic":false}
