tellraw @s {"text":"===== 宁荣荣 · 史莱克七怪·七宝琉璃塔 =====","italic":false,"color":"gold","bold":true}
tellraw @s {"text":"“有我的七宝琉璃塔增幅，你们只管往前冲！”","italic":false,"color":"white"}
tellraw @s {"text":"七宝琉璃塔的增幅能让队伍攻防速全面提升。","italic":false,"color":"gray"}
tellraw @s [{"text":"🎁 接受七宝琉璃塔的祝福（吸收护盾 IV 120 秒）（仅限一次）","color":"green","bold":true,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 103"},"hoverEvent":{"action":"show_text","contents":"点击领取"}}]
tellraw @s {"text":"===== 宁荣荣 · 九彩神女位传承 =====","italic":false,"color":"light_purple","bold":true}
execute if score @s dl_god_done matches 1 run tellraw @s {"text":"你已拥有神位，无法再继承九彩神女位。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 unless score @s dl_power matches 90.. run tellraw @s {"text":"九彩神女考验：需魂力达到 90 级、九环圆满，并备齐九彩染料。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_power matches 90.. unless score @s dl_rings matches 9.. run tellraw @s {"text":"九彩神女考验：需九环圆满（吸收九枚魂环）。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_power matches 90.. if score @s dl_rings matches 9.. run tellraw @s [{"text":"🌈 点亮九彩莲台：红/橙/黄/绿/蓝/紫/品红/青/粉 染料各 1（单线选择）","color":"light_purple","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/god/trial_jiucai"},"hoverEvent":{"action":"show_text","contents":"消耗九种染料，完成九彩神女考验，继承九彩神女位"}}]
