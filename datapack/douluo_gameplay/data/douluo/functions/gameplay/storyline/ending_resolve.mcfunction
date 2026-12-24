execute if score @s dl_story_final matches 2 unless score @s dl_story_end matches 1.. run function douluo:gameplay/storyline/ending_3
execute if score @s dl_story_final matches 1 if score @s dl_story_path matches 1 unless score @s dl_story_end matches 1.. run function douluo:gameplay/storyline/ending_1
execute if score @s dl_story_final matches 1 if score @s dl_story_path matches 2 unless score @s dl_story_end matches 1.. run function douluo:gameplay/storyline/ending_2
execute if score @s dl_story_final matches 1 unless score @s dl_story_path matches 1..2 unless score @s dl_story_end matches 1.. run function douluo:gameplay/storyline/ending_4
execute if score @s dl_story_final matches 3 unless score @s dl_story_end matches 1.. run function douluo:gameplay/storyline/ending_4
