tellraw @s {"text":"===== 调查痕迹 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"这处痕迹你早已调查过了。血迹已经干涸，只剩下风穿过老树梢的沙沙声。","color":"gray","italic":false}
tellraw @s {"text":"你又蹲下身看了一遍——同样的断口、同样的掌印，没有什么新的线索。","color":"gray","italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]