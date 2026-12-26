tellraw @s {"text":"===== 宁荣荣 · 史莱克七怪·七宝琉璃塔 =====","italic":false,"color":"gold","bold":true}
tellraw @s {"text":"“有我的七宝琉璃塔增幅，你们只管往前冲！”","italic":false,"color":"white"}
tellraw @s {"text":"七宝琉璃塔的增幅能让队伍攻防速全面提升。","italic":false,"color":"gray"}
tellraw @s [{"text":"🎁 接受七宝琉璃塔的祝福（吸收护盾 IV 120 秒）（仅限一次）","color":"green","bold":true,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 103"},"hoverEvent":{"action":"show_text","contents":"点击领取"}}]
tellraw @s {"text":"===== 宁荣荣 · 九彩神女位传承 =====","italic":false,"color":"light_purple","bold":true}
execute if score @s dl_god_done matches 1 run tellraw @s {"text":"你已拥有神位，无法再继承其他神位。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 unless score @s dl_story matches 15.. run tellraw @s {"text":"神位试炼在主线《蚀魂暗线》完结后才开启。","italic":false,"color":"yellow"}
execute if score @s dl_god_done matches 0 if score @s dl_story matches 15.. unless score @s dl_power matches 90.. run tellraw @s {"text":"九彩神女考：需魂力达到 90 级。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_story matches 15.. if score @s dl_power matches 90.. unless score @s dl_rings matches 9.. run tellraw @s {"text":"九彩神女考：需九环圆满（吸收九枚魂环）。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_story matches 15.. if score @s dl_power matches 90.. if score @s dl_rings matches 9.. run tellraw @s [{"text":"▶ 进入神域 · 九彩神女考（单线选择，继承后无法更改）","color":"light_purple","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/god/trial_start_jiucai"},"hoverEvent":{"action":"show_text","contents":"传送至神域九彩神女考试炼场；携带九色染料各 1，按红橙黄绿蓝紫品红青粉顺序踏过九莲瓣"}}]
execute if score @s dl_god_trial matches 6 run tellraw @s [{"text":"↩ 继续当前九彩神女考试炼（保留已完成的进度）","color":"gold","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/god/trial_start_jiucai"}}]
