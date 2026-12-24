execute unless score @s dl_story matches 14 run tellraw @s {"text":"现在还不是决定魂核归属的时候。","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 14 if score @s dl_story_final matches 0 run tellraw @s {"text":"===== 摧毁魂核 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 14 if score @s dl_story_final matches 0 run scoreboard players set @s dl_story_final 1
execute if score @s dl_story matches 14 if score @s dl_story_final matches 1 run function douluo:gameplay/storyline/ending_resolve
