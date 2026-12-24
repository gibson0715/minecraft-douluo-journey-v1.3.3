# 第一章：村口老树 3 处线索 → 追踪并击退蚀魂哨兵
scoreboard players set #clue_before dl_tmp 0
execute if entity @s[tag=dl_ch1_got1] run scoreboard players add #clue_before dl_tmp 1
execute if entity @s[tag=dl_ch1_got2] run scoreboard players add #clue_before dl_tmp 1
execute if entity @s[tag=dl_ch1_got3] run scoreboard players add #clue_before dl_tmp 1
execute at @s if entity @e[type=minecraft:item_display,tag=dl_clue_ch1_1,distance=..8] run tag @s add dl_ch1_got1
execute at @s if entity @e[type=minecraft:item_display,tag=dl_clue_ch1_2,distance=..8] run tag @s add dl_ch1_got2
execute at @s if entity @e[type=minecraft:item_display,tag=dl_clue_ch1_3,distance=..8] run tag @s add dl_ch1_got3
scoreboard players set #clue_after dl_tmp2 0
execute if entity @s[tag=dl_ch1_got1] run scoreboard players add #clue_after dl_tmp2 1
execute if entity @s[tag=dl_ch1_got2] run scoreboard players add #clue_after dl_tmp2 1
execute if entity @s[tag=dl_ch1_got3] run scoreboard players add #clue_after dl_tmp2 1
execute if score #clue_after dl_tmp2 > #clue_before dl_tmp run scoreboard players add @s dl_story_clue 1
execute if entity @s[tag=dl_ch1_track] run return 0
execute unless entity @s[tag=dl_ch1_got1] unless entity @s[tag=dl_ch1_got2] unless entity @s[tag=dl_ch1_got3] at @s unless entity @e[type=minecraft:item_display,tag=dl_clue_ch1_1,distance=..8] unless entity @e[type=minecraft:item_display,tag=dl_clue_ch1_2,distance=..8] unless entity @e[type=minecraft:item_display,tag=dl_clue_ch1_3,distance=..8] run return 0
execute if score @s dl_story_clue matches 1 run title @s actionbar {"text":"村口调查：发现第 1 / 3 处线索","color":"aqua"}
execute if score @s dl_story_clue matches 2 run title @s actionbar {"text":"村口调查：发现第 2 / 3 处线索","color":"aqua"}
execute if entity @s[tag=dl_ch1_got1] if entity @s[tag=dl_ch1_got2] if entity @s[tag=dl_ch1_got3] if entity @s[tag=!dl_ch1_track] if entity @s[tag=!dl_ch1_done] run function douluo:gameplay/storyline/ch1_spawn_foes
