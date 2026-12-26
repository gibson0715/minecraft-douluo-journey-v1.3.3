tellraw @s {"text":"===== 唐晨 · 杀戮之王·修罗斗罗 =====","italic":false,"color":"gold","bold":true}
tellraw @s {"text":"“百胜者，才有资格站在修罗王座之前。”","italic":false,"color":"white"}
tellraw @s {"text":"挑战信息：杀戮之王·修罗斗罗 ｜ 推荐魂力 Lv.80 ｜ 推荐战力 7500 ｜ 奖励 300 金魂币 + 15 魂环结晶 + 8 魂骨碎片 + 魂环","italic":false,"color":"aqua"}
tellraw @s {"text":"点击下方按钮即可发起挑战：将进入独立、平坦、禁止破坏方块的 Boss 战场，避免波及主世界；胜利后自动返回此处。","italic":false,"color":"gray"}
tellraw @s [{"text":"⚔ 发起挑战：唐晨（Lv.80）（需先在杀戮之都达成百胜）","color":"red","bold":true,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 90"},"hoverEvent":{"action":"show_text","contents":"进入独立 Boss 战场挑战 唐晨（推荐 Lv.80，附近 16 格队友一同参战）"}}]
tellraw @s {"text":"===== 唐晨 · 修罗神位传承 =====","italic":false,"color":"dark_red","bold":true}
execute if score @s dl_god_done matches 1 run tellraw @s {"text":"你已拥有神位，无法再继承其他神位。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 unless score @s dl_story matches 15.. run tellraw @s {"text":"神位试炼在主线《蚀魂暗线》完结后才开启。","italic":false,"color":"yellow"}
execute if score @s dl_god_done matches 0 if score @s dl_story matches 15.. unless score @s dl_power matches 90.. run tellraw @s {"text":"修罗神考：需魂力达到 90 级。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_story matches 15.. if score @s dl_power matches 90.. unless score @s dl_rings matches 9.. run tellraw @s {"text":"修罗神考：需九环圆满（吸收九枚魂环）。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_story matches 15.. if score @s dl_power matches 90.. if score @s dl_rings matches 9.. unless entity @s[tag=dl_killing_domain_awakened] run tellraw @s {"text":"修罗神考：需在杀戮之都达成百胜、觉醒杀神领域并击败杀戮之王唐晨。","italic":false,"color":"yellow"}
execute if score @s dl_god_done matches 0 if score @s dl_story matches 15.. if score @s dl_power matches 90.. if score @s dl_rings matches 9.. if entity @s[tag=dl_killing_domain_awakened] run tellraw @s [{"text":"▶ 进入神域 · 修罗神考（单线选择，继承后无法更改）","color":"dark_red","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/god/trial_start_asura"},"hoverEvent":{"action":"show_text","contents":"传送至神域修罗神考试炼场；参悟三座剑碑并击败修罗剑影"}}]
execute if score @s dl_god_trial matches 2 run tellraw @s [{"text":"↩ 继续当前修罗神考试炼（保留已完成的进度）","color":"gold","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/god/trial_start_asura"}}]
