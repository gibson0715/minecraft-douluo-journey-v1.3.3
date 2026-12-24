tellraw @s {"text":"===== 青禾 · 失窃证据 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"青禾把失窃记录和凝魂露残液摆在你面前：“这两样东西交给谁，都可能引来杀身之祸。”","color":"white","bold":false,"italic":false}
tellraw @s {"text":"这个选择会永久生效，并影响后续 NPC 的态度、额外赠与和终章结局。","color":"dark_gray","bold":false,"italic":false}
tellraw @s [{"text":"[交给天斗皇室（秦岳）]","color":"green","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 212"},"hoverEvent":{"action":"show_text","contents":{"text":"皇室会公开追查，但也会把你推上台面","italic":false}}}]
tellraw @s [{"text":"[交给七宝琉璃宗自查]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 213"},"hoverEvent":{"action":"show_text","contents":{"text":"宗门会欠你一份人情","italic":false}}}]
tellraw @s [{"text":"[烧掉证据，只记在心里]","color":"yellow","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 214"},"hoverEvent":{"action":"show_text","contents":{"text":"不打草惊蛇，独自查下去","italic":false}}}]
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
