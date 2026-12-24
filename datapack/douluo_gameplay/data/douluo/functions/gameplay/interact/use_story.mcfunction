# 右键 NPC/Boss 入口：重新扫描最近对象，并把编号送入原 talk_dispatch 流程
function douluo:gameplay/story/scan
scoreboard players operation @s dl_trigger = @s dl_story_near
execute if score @s dl_trigger matches 1.. run function douluo:gameplay/story/talk_dispatch
scoreboard players set @s dl_trigger 0
