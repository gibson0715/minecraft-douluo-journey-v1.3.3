tellraw @s {"text":"===== 比比东 · 武魂殿教皇·死亡蛛皇 =====","italic":false,"color":"gold","bold":true}
tellraw @s {"text":"“教皇殿不是善地。你既敢站在这里，想必已做好面对死亡蛛皇的准备。”","italic":false,"color":"white"}
tellraw @s {"text":"挑战信息：武魂殿教皇·死亡蛛皇 ｜ 推荐魂力 Lv.75 ｜ 推荐战力 6000 ｜ 奖励 180 金魂币 + 12 魂环结晶 + 5 魂骨碎片 + 魂环","italic":false,"color":"aqua"}
tellraw @s {"text":"点击下方按钮即可发起挑战：将进入独立、平坦、禁止破坏方块的 Boss 战场，避免波及主世界；胜利后自动返回此处。","italic":false,"color":"gray"}
tellraw @s [{"text":"⚔ 发起挑战：比比东（Lv.75）","color":"red","bold":true,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 92"},"hoverEvent":{"action":"show_text","contents":"进入独立 Boss 战场挑战 比比东（推荐 Lv.75，附近 16 格队友一同参战）"}}]
tellraw @s {"text":"===== 比比东 · 罗刹神位传承 =====","italic":false,"color":"dark_purple","bold":true}
execute if score @s dl_god_done matches 1 run tellraw @s {"text":"你已拥有神位，无法再继承罗刹神位。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 unless score @s dl_power matches 90.. run tellraw @s {"text":"罗刹神考：需魂力达到 90 级、九环圆满，并击败深海魔鲸王。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_power matches 90.. unless score @s dl_rings matches 9.. run tellraw @s {"text":"罗刹神考：需九环圆满（吸收九枚魂环）。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_power matches 90.. if score @s dl_rings matches 9.. unless entity @s[tag=dl_boss_whale_win] run tellraw @s {"text":"罗刹神考：先前往瀚海城港口外海击败深海魔鲸王。","italic":false,"color":"yellow"}
execute if score @s dl_god_done matches 0 if score @s dl_power matches 90.. if score @s dl_rings matches 9.. if entity @s[tag=dl_boss_whale_win] run tellraw @s [{"text":"👑 继承罗刹神位（单线选择，继承后无法更改）","color":"dark_purple","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/god/ascend_rakshasa"},"hoverEvent":{"action":"show_text","contents":"完成罗刹神考，获得金色神赐魂环、第十魂技与全属性+30%"}}]
