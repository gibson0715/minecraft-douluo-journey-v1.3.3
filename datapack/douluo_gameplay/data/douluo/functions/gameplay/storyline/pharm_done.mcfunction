tag @s remove dl_story_pharmacy_hunt
tag @s add dl_story_pharmacy_done
scoreboard players set @s dl_story_clue 0
playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.8 1.1
title @s actionbar {"text":"蚀魂执事已退 · 回七宝药庐找侍女青禾","color":"gold"}
tellraw @s {"text":"【第三章·药庐】追踪刺客已被击退。回七宝药庐找青禾，听取失窃证词。","color":"yellow","bold":false,"italic":false}
