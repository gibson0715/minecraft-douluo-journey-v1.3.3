tellraw @s [{"text":"[[DLN]]魂力不足！吸收下一魂环需要魂力 ","italic":false,"color":"red"},{"score":{"name":"#need","objective":"dl_tmp"},"color":"yellow"},{"text":"（当前 ","italic":false,"color":"gray"},{"score":{"name":"@s","objective":"dl_power"},"color":"aqua"},{"text":"）","italic":false,"color":"gray"}]
playsound minecraft:block.note_block.bass master @s ~ ~ ~ 0.7 0.7
function douluo:gameplay/ring/return_ring
