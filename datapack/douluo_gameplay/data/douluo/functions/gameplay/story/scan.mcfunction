scoreboard players set @s dl_story_near 0
# 性能：先做一次 22 格内任意 marker 的存在性检测，野外无 NPC 时不再执行 50 条剧情 NPC 探测；原编号判定在 scan_nearby 中保持不变
execute at @s if entity @e[type=minecraft:marker,distance=..22] run function douluo:gameplay/story/scan_nearby
execute unless score @s dl_story_near = @s dl_story_shown run function douluo:gameplay/story/prompt_show
execute if score @s dl_story_near matches 0 run scoreboard players set @s dl_story_shown 0