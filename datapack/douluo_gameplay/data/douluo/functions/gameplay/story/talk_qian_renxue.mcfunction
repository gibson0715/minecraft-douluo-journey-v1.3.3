tellraw @s {"text":"===== 千仞雪 · 天斗皇室·六翼天使 =====","italic":false,"color":"gold","bold":true}
tellraw @s {"text":"“六翼天使的荣光，不属于心怀怯懦之人。”","italic":false,"color":"white"}
tellraw @s {"text":"天斗皇宫暗流涌动，六翼天使的圣光克制一切邪祟。","italic":false,"color":"gray"}
tellraw @s [{"text":"🎁 收下天使圣物（魂力药剂 ×1）（仅限一次）","color":"green","bold":true,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 105"},"hoverEvent":{"action":"show_text","contents":"点击领取"}}]
tellraw @s {"text":"===== 千仞雪 · 天使神位传承 =====","italic":false,"color":"gold","bold":true}
execute if score @s dl_god_done matches 1 run tellraw @s {"text":"你已拥有神位，无法再继承天使神位。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 unless score @s dl_power matches 90.. run tellraw @s {"text":"天使神考：需魂力达到 90 级、九环圆满，并击败教皇比比东。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_power matches 90.. unless score @s dl_rings matches 9.. run tellraw @s {"text":"天使神考：需九环圆满（吸收九枚魂环）。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_power matches 90.. if score @s dl_rings matches 9.. unless entity @s[tag=dl_boss_bi_dong_win] run tellraw @s {"text":"天使神考：先去武魂城教皇殿击败教皇·比比东。","italic":false,"color":"yellow"}
execute if score @s dl_god_done matches 0 if score @s dl_power matches 90.. if score @s dl_rings matches 9.. if entity @s[tag=dl_boss_bi_dong_win] run tellraw @s [{"text":"👑 继承天使神位（单线选择，继承后无法更改）","color":"gold","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/god/ascend_angel"},"hoverEvent":{"action":"show_text","contents":"完成天使神考，获得金色神赐魂环、第十魂技与全属性+30%"}}]
