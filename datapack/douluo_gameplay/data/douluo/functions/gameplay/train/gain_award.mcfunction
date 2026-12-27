# v1.3.0：魂兽 / Boss 击杀与 FTB 任务奖励的统一修为入口（调用前把数值写入 #gain_award dl_tmp，再 execute as <玩家> run 本函数）
function douluo:gameplay/train/refresh
execute if score #gain_award dl_tmp matches 1.. run scoreboard players operation @s dl_exp += #gain_award dl_tmp
function douluo:gameplay/train/resolve
tellraw @s [{"text":"[[DLN]]修为 +","color":"aqua","italic":false},{"score":{"name":"#gain_award","objective":"dl_tmp"},"color":"yellow"},{"text":"  →  魂力 Lv.","color":"aqua","italic":false},{"score":{"name":"@s","objective":"dl_power"},"color":"gold"},{"text":"（","color":"gray"},{"score":{"name":"@s","objective":"dl_exp"},"color":"gray"},{"text":" / ","color":"gray"},{"score":{"name":"@s","objective":"dl_exp_need"},"color":"gray"},{"text":"）","color":"gray"}]
