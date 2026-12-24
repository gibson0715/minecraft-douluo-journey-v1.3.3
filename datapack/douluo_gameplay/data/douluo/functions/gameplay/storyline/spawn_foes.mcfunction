# 湖畔三处营地波次：按 dl_story_camp_wave 0/1/2 派发
execute if score @s dl_story_camp_wave matches 0 run function douluo:gameplay/storyline/wave_0
execute if score @s dl_story_camp_wave matches 1 run function douluo:gameplay/storyline/wave_1
execute if score @s dl_story_camp_wave matches 2 run function douluo:gameplay/storyline/wave_2
