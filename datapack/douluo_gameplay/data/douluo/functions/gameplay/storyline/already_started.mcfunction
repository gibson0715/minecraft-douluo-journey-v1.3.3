tellraw @s {"text":"===== 主线 · 蚀魂暗线 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"你已经踏上了这条路，无需重新开启。","color":"gray","bold":false,"italic":false}
tellraw @s {"text":"下一步目标可通过下方按钮查看。","color":"gray","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
