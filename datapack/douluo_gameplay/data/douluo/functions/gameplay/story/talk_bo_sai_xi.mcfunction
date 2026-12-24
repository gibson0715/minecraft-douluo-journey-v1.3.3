tellraw @s {"text":"===== 波塞西 · 海神岛大祭司 =====","italic":false,"color":"gold","bold":true}
tellraw @s {"text":"“海神岛的试炼，不是谁都能承受的。”","italic":false,"color":"white"}
execute if score @s dl_seagod matches 0 run tellraw @s {"text":"波塞西望向海神殿深处：“海神大人离去前留下了海神九考的传承。若你有心继承海神神位，便以九考证明自己。”","color":"aqua","italic":false}
execute if score @s dl_seagod matches 0 run tellraw @s {"text":"海神九考需魂力达到 70 级；开启后进入全新的独立维度「海神领域」，依次完成九项考核。","color":"gray","italic":false}
execute if score @s dl_seagod matches 0 run tellraw @s [{"text":"[接受 · 开启海神九考]","color":"aqua","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/seagod/start"},"hoverEvent":{"action":"show_text","contents":{"text":"开启海神神位传承主线（需魂力 70 级）","italic":false}}}]
execute if score @s dl_seagod matches 1..9 run tellraw @s {"text":"海神九考进行中：第 ","color":"aqua","italic":false,"extra":[{"score":{"name":"@s","objective":"dl_seagod"},"color":"yellow"},{"text":" 考 / 9 ｜ 海神亲和力 ","color":"aqua"},{"score":{"name":"@s","objective":"dl_seagod_affinity"},"color":"aqua"},{"text":"%","color":"aqua"}]}
execute if score @s dl_seagod matches 1..9 run tellraw @s [{"text":"[进入海神领域 · 继续当前考核]","color":"gold","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/seagod/enter"},"hoverEvent":{"action":"show_text","contents":{"text":"传送到海神领域当前考核的起点","italic":false}}}]
execute if score @s dl_seagod matches 9 run tellraw @s [{"text":"[重新显示七情考验]","color":"aqua","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/seagod/trial9_show"},"hoverEvent":{"action":"show_text","contents":{"text":"重新显示当前七情幻境提示与按钮","italic":false}}}]
execute if score @s dl_seagod matches 10 run tellraw @s {"text":"海神九考已圆满——你已是海神神位的继承者。海神之心与海神神装的荣光与你同在。","color":"aqua","bold":true,"italic":false}
tellraw @s {"text":"挑战信息：海神岛大祭司 ｜ 推荐魂力 Lv.70 ｜ 推荐战力 7800 ｜ 奖励 160 金魂币 + 10 魂环结晶 + 5 魂骨碎片 + 魂环","italic":false,"color":"aqua"}
tellraw @s {"text":"点击下方按钮即可发起挑战：将进入独立、平坦、禁止破坏方块的 Boss 战场，避免波及主世界；胜利后自动返回此处。","italic":false,"color":"gray"}
tellraw @s [{"text":"⚔ 发起挑战：波塞西（Lv.70）","color":"red","bold":true,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 89"},"hoverEvent":{"action":"show_text","contents":"进入独立 Boss 战场挑战 波塞西（推荐 Lv.70，附近 16 格队友一同参战）"}}]
