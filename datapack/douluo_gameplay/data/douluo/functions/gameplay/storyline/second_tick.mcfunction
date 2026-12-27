scoreboard players add @a dl_story 0
scoreboard players add @a dl_story_choice1 0
scoreboard players add @a dl_story_choice2 0
scoreboard players add @a dl_story_path 0
scoreboard players add @a dl_story_final 0
scoreboard players add @a dl_story_end 0
scoreboard players add @a dl_story_clue 0
scoreboard players add @a dl_story_camp_wave 0
scoreboard players add @a dl_story_shards 0
# 第一章：蚀魂哨兵清空 → 可接信
execute as @a[tag=dl_ch1_track] at @s if dimension minecraft:overworld if score @s dl_story matches 1 if score @s dl_hunt_id matches 1.. if score @s dl_hunt_left matches 0 run function douluo:gameplay/storyline/ch1_foes_done
execute as @a[tag=dl_ch1_track] at @s if dimension minecraft:overworld if score @s dl_story matches 1 unless score @s dl_hunt_left matches 0 run function douluo:gameplay/storyline/hunt_check
execute as @a[tag=dl_ch1_track] at @s if dimension minecraft:overworld if score @s dl_story matches 1 if entity @s[tag=dl_hunt_missing] run tag @s remove dl_ch1_track
tag @a[tag=dl_hunt_missing] remove dl_hunt_missing
# 第三章：药庐精英清空
execute as @a[tag=dl_story_pharmacy_hunt] at @s if dimension minecraft:overworld if score @s dl_story matches 8 if score @s dl_hunt_id matches 1.. if score @s dl_hunt_left matches 0 run function douluo:gameplay/storyline/pharm_done
execute as @a[tag=dl_story_pharmacy_hunt] at @s if dimension minecraft:overworld if score @s dl_story matches 8 unless score @s dl_hunt_left matches 0 run function douluo:gameplay/storyline/hunt_check
execute as @a[tag=dl_story_pharmacy_hunt] at @s if dimension minecraft:overworld if score @s dl_story matches 8 if entity @s[tag=dl_hunt_missing] run tag @s remove dl_story_pharmacy_hunt
tag @a[tag=dl_hunt_missing] remove dl_hunt_missing
# 第四章：档案守卫清空
execute as @a[tag=dl_story_archive_hunt] at @s if dimension minecraft:overworld if score @s dl_story matches 9 if score @s dl_hunt_id matches 1.. if score @s dl_hunt_left matches 0 run function douluo:gameplay/storyline/arch_done
execute as @a[tag=dl_story_archive_hunt] at @s if dimension minecraft:overworld if score @s dl_story matches 9 unless score @s dl_hunt_left matches 0 run function douluo:gameplay/storyline/hunt_check
execute as @a[tag=dl_story_archive_hunt] at @s if dimension minecraft:overworld if score @s dl_story matches 9 if entity @s[tag=dl_hunt_missing] run tag @s remove dl_story_archive_hunt
tag @a[tag=dl_hunt_missing] remove dl_hunt_missing
# 湖畔三处营地波次清空
execute as @a[tag=dl_story_clear_tag] at @s if dimension minecraft:overworld if score @s dl_story matches 5 if score @s dl_hunt_id matches 1.. if score @s dl_hunt_left matches 0 run function douluo:gameplay/storyline/camp_done
execute as @a[tag=dl_story_clear_tag] at @s if dimension minecraft:overworld if score @s dl_story matches 5 unless score @s dl_hunt_left matches 0 run function douluo:gameplay/storyline/hunt_check
execute as @a[tag=dl_story_clear_tag] at @s if dimension minecraft:overworld if score @s dl_story matches 5 if entity @s[tag=dl_hunt_missing] run tag @s remove dl_story_clear_tag
tag @a[tag=dl_hunt_missing] remove dl_hunt_missing
# 腥红祭坛：夜溟二/三阶段（按最大生命比例）与胜利判定
execute as @a[tag=dl_story_boss_fight] at @s if dimension douluo:scarlet_altar if entity @e[type=!minecraft:player,tag=dl_story_boss,distance=..120] run function douluo:gameplay/storyline/scarlet/hp_check
execute as @a[tag=dl_story_boss_fight] at @s if dimension douluo:scarlet_altar if score @s dl_story matches 13 if entity @s[tag=dl_scarlet_defeated] run function douluo:gameplay/storyline/final_win

tag @a[tag=dl_scarlet_defeated] remove dl_scarlet_defeated
execute as @a[tag=dl_story_boss_fight] at @s unless dimension douluo:scarlet_altar run tag @s remove dl_story_boss_fight
execute as @a[tag=dl_story_boss_fight] at @s if dimension douluo:scarlet_altar unless entity @e[tag=dl_story_boss,distance=..120] run function douluo:gameplay/storyline/scarlet/exit_scarlet
