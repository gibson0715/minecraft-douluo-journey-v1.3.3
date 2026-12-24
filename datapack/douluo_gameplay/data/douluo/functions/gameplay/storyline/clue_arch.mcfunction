# 武魂城档案库：3 卷宗 → 档案守卫
execute if entity @s[tag=dl_story_archive_hunt] run return 0
scoreboard players set #clue_before dl_tmp 0
execute if entity @s[tag=dl_arch_got1] run scoreboard players add #clue_before dl_tmp 1
execute if entity @s[tag=dl_arch_got2] run scoreboard players add #clue_before dl_tmp 1
execute if entity @s[tag=dl_arch_got3] run scoreboard players add #clue_before dl_tmp 1
execute at @s if entity @e[type=minecraft:item_display,tag=dl_clue_arch_1,distance=..8] run tag @s add dl_arch_got1
execute at @s if entity @e[type=minecraft:item_display,tag=dl_clue_arch_2,distance=..8] run tag @s add dl_arch_got2
execute at @s if entity @e[type=minecraft:item_display,tag=dl_clue_arch_3,distance=..8] run tag @s add dl_arch_got3
scoreboard players set #clue_after dl_tmp2 0
execute if entity @s[tag=dl_arch_got1] run scoreboard players add #clue_after dl_tmp2 1
execute if entity @s[tag=dl_arch_got2] run scoreboard players add #clue_after dl_tmp2 1
execute if entity @s[tag=dl_arch_got3] run scoreboard players add #clue_after dl_tmp2 1
execute if score #clue_after dl_tmp2 > #clue_before dl_tmp run scoreboard players add @s dl_story_clue 1
execute unless entity @s[tag=dl_arch_got1] unless entity @s[tag=dl_arch_got2] unless entity @s[tag=dl_arch_got3] at @s unless entity @e[type=minecraft:item_display,tag=dl_clue_arch_1,distance=..8] unless entity @e[type=minecraft:item_display,tag=dl_clue_arch_2,distance=..8] unless entity @e[type=minecraft:item_display,tag=dl_clue_arch_3,distance=..8] run return 0
execute if entity @s[tag=dl_arch_got1] if entity @s[tag=dl_arch_got2] if entity @s[tag=dl_arch_got3] run function douluo:gameplay/storyline/arch_spawn_guards
execute if score @s dl_story_clue matches 1 run title @s actionbar {"text":"档案库调查：找到第 1 / 3 卷卷宗","color":"aqua"}
execute if score @s dl_story_clue matches 2 run title @s actionbar {"text":"档案库调查：找到第 2 / 3 卷卷宗","color":"aqua"}
