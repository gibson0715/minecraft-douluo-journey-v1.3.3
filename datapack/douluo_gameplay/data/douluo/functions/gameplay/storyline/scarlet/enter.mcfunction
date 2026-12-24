# 进入独立副本「腥红祭坛」并重置 Boss（支持中途退出后从影七处重返）
# 先传送再建造：确保 (0,0) 区块已加载，避免跨维度未加载区块时 block 判定失效
tag @s add dl_story_boss_fight
scoreboard players set @s dl_story 13
execute in douluo:scarlet_altar run tp @s 0.5 -20 14.5 180 0
function douluo:gameplay/storyline/scarlet/ensure_arena
execute at @s run kill @e[type=!minecraft:player,tag=dl_story_boss,distance=..120]
execute at @s run kill @e[type=!minecraft:player,tag=dl_story_boss_model,distance=..120]
execute at @s run kill @e[type=!minecraft:player,tag=dl_story_tentacle,distance=..120]
execute as @s at @s run function douluo:gameplay/storyline/scarlet/spawn_boss