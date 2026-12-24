scoreboard players add @a dl_story 0
scoreboard players add @a dl_story_choice1 0
scoreboard players add @a dl_story_choice2 0
scoreboard players add @a dl_story_path 0
scoreboard players add @a dl_story_final 0
scoreboard players add @a dl_story_end 0
execute as @a[tag=dl_story_clear_tag] at @s if dimension minecraft:overworld if score @s dl_story matches 5 unless entity @e[type=!minecraft:player,tag=dl_story_foe,distance=..160] run function douluo:gameplay/storyline/camp_done
execute as @a[tag=dl_story_boss_fight] at @s if dimension douluo:slaughter_city if score @s dl_story matches 13 unless entity @e[type=!minecraft:player,tag=dl_story_boss,distance=..160] run function douluo:gameplay/storyline/final_win
