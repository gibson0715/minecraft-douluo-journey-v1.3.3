tellraw @s {"text":"===== 千仞雪 · 天斗皇室·六翼天使 =====","italic":false,"color":"gold","bold":true}
tellraw @s {"text":"“六翼天使的荣光，不属于心怀怯懦之人。”","italic":false,"color":"white"}
tellraw @s {"text":"天斗皇宫暗流涌动，六翼天使的圣光克制一切邪祟。","italic":false,"color":"gray"}
tellraw @s [{"text":"🎁 收下天使圣物（魂力药剂 ×1）（仅限一次）","color":"green","bold":true,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 105"},"hoverEvent":{"action":"show_text","contents":"点击领取"}}]
tellraw @s {"text":"===== 千仞雪 · 天使神位传承 =====","italic":false,"color":"gold","bold":true}
execute if score @s dl_god_done matches 1 run tellraw @s {"text":"你已拥有神位，无法再继承其他神位。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 unless score @s dl_story matches 15.. run tellraw @s {"text":"神位试炼在主线《蚀魂暗线》完结后才开启。","italic":false,"color":"yellow"}
execute if score @s dl_god_done matches 0 if score @s dl_story matches 15.. unless score @s dl_power matches 90.. run tellraw @s {"text":"天使神考：需魂力达到 90 级。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_story matches 15.. if score @s dl_power matches 90.. unless score @s dl_rings matches 9.. run tellraw @s {"text":"天使神考：需九环圆满（吸收九枚魂环）。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_story matches 15.. if score @s dl_power matches 90.. if score @s dl_rings matches 9.. unless entity @s[tag=dl_boss_bi_dong_win] run tellraw @s {"text":"天使神考：需先在武魂城教皇殿击败教皇·比比东。","italic":false,"color":"yellow"}
execute if score @s dl_god_done matches 0 if score @s dl_story matches 15.. if score @s dl_power matches 90.. if score @s dl_rings matches 9.. if entity @s[tag=dl_boss_bi_dong_win] run tellraw @s [{"text":"▶ 进入神域 · 天使神考（单线选择，继承后无法更改）","color":"gold","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/god/trial_start_angel"},"hoverEvent":{"action":"show_text","contents":"传送至神域天使神考试炼场；点亮四座圣火台并击败堕天使幻影"}}]
execute if score @s dl_god_trial matches 3 run tellraw @s [{"text":"↩ 继续当前天使神考试炼（保留已完成的进度）","color":"gold","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/god/trial_start_angel"}}]
