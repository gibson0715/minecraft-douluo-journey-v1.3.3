execute if entity @s[tag=dl_shard_got1] run scoreboard players add @s dl_story_shards 1
execute if entity @s[tag=dl_shard_got2] run scoreboard players add @s dl_story_shards 1
execute if entity @s[tag=dl_shard_got3] run scoreboard players add @s dl_story_shards 1
execute if score @s dl_story_shards matches 1 run title @s actionbar {"text":"已摧毁魂核碎片 1 / 3","color":"red"}
execute if score @s dl_story_shards matches 2 run title @s actionbar {"text":"已摧毁魂核碎片 2 / 3","color":"red"}
