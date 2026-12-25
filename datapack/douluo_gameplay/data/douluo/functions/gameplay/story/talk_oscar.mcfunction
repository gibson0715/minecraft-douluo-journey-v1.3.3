tellraw @s {"text":"===== 奥斯卡 · 史莱克七怪·食物系魂师 =====","italic":false,"color":"gold","bold":true}
tellraw @s {"text":"“香肠来咯——恢复大香肠，解毒大香肠，要哪一根？”","italic":false,"color":"white"}
tellraw @s {"text":"食物系魂师的补给最可靠，记得常备解毒与恢复。","italic":false,"color":"gray"}
tellraw @s [{"text":"🎁 领取奥斯卡特制恢复香肠（疗伤药 ×2）（仅限一次）","color":"green","bold":true,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 102"},"hoverEvent":{"action":"show_text","contents":"点击领取"}}]
tellraw @s {"text":"===== 奥斯卡 · 食神位传承 =====","italic":false,"color":"gold","bold":true}
execute if score @s dl_god_done matches 1 run tellraw @s {"text":"你已拥有神位，无法再继承食神位。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 unless score @s dl_power matches 90.. run tellraw @s {"text":"食神考验：需魂力达到 90 级、九环圆满，并备齐食神宴食材。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_power matches 90.. unless score @s dl_rings matches 9.. run tellraw @s {"text":"食神考验：需九环圆满（吸收九枚魂环）。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_power matches 90.. if score @s dl_rings matches 9.. run tellraw @s [{"text":"🍖 呈上食神宴：面包、熟牛排、金苹果、蛋糕、蜂蜜瓶各 1（单线选择）","color":"gold","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/god/trial_food"},"hoverEvent":{"action":"show_text","contents":"消耗上述五种食材，完成食神考验，继承食神位"}}]
