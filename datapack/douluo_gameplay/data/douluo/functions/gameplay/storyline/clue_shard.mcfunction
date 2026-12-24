# 终章前奏：摧毁黑市 3 枚魂核碎片
scoreboard players set #clue_before dl_tmp 0
execute if entity @s[tag=dl_shard_got1] run scoreboard players add #clue_before dl_tmp 1
execute if entity @s[tag=dl_shard_got2] run scoreboard players add #clue_before dl_tmp 1
execute if entity @s[tag=dl_shard_got3] run scoreboard players add #clue_before dl_tmp 1
execute at @s if entity @e[type=minecraft:item_display,tag=dl_clue_shard_1,distance=..8] run tag @s add dl_shard_got1
execute at @s if entity @e[type=minecraft:item_display,tag=dl_clue_shard_2,distance=..8] run tag @s add dl_shard_got2
execute at @s if entity @e[type=minecraft:item_display,tag=dl_clue_shard_3,distance=..8] run tag @s add dl_shard_got3
scoreboard players set #clue_after dl_tmp2 0
execute if entity @s[tag=dl_shard_got1] run scoreboard players add #clue_after dl_tmp2 1
execute if entity @s[tag=dl_shard_got2] run scoreboard players add #clue_after dl_tmp2 1
execute if entity @s[tag=dl_shard_got3] run scoreboard players add #clue_after dl_tmp2 1
execute if score #clue_after dl_tmp2 > #clue_before dl_tmp run scoreboard players set @s dl_story_shards 0
execute if entity @s[tag=dl_shard_got1] run scoreboard players add @s dl_story_shards 0
execute if score #clue_after dl_tmp2 > #clue_before dl_tmp run function douluo:gameplay/storyline/shard_count
execute if score @s dl_story_shards matches 3 unless entity @s[tag=dl_story_shards_done] run function douluo:gameplay/storyline/shards_done
