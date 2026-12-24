tellraw @s {"text":"========== 武魂觉醒 ==========","italic":false,"color":"gold","bold":true}
tellraw @s {"text":"请选择你的武魂方向（点击下方选项，选定后在该方向武魂池随机觉醒）：","italic":false,"color":"white"}
tellraw @s [{"text":"[强攻系] ","color":"red","bold":true,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 1"},"hoverEvent":{"action":"show_text","contents":"强攻系：正面攻坚、爆发伤害与压制"}},{"text":"正面攻坚、爆发伤害与压制","italic":false,"color":"gray"}]
tellraw @s [{"text":"[敏攻系] ","color":"aqua","bold":true,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 2"},"hoverEvent":{"action":"show_text","contents":"敏攻系：高速突进、灵活走位与追击"}},{"text":"高速突进、灵活走位与追击","italic":false,"color":"gray"}]
tellraw @s [{"text":"[控制系] ","color":"green","bold":true,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 3"},"hoverEvent":{"action":"show_text","contents":"控制系：束缚、削弱与掌控战场"}},{"text":"束缚、削弱与掌控战场","italic":false,"color":"gray"}]
tellraw @s [{"text":"[辅助系] ","color":"light_purple","bold":true,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 4"},"hoverEvent":{"action":"show_text","contents":"辅助系：治疗、增益与团队守护"}},{"text":"治疗、增益与团队守护","italic":false,"color":"gray"}]
tellraw @s [{"text":"[食物系] ","color":"gold","bold":true,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 5"},"hoverEvent":{"action":"show_text","contents":"食物系：恢复魂力、治疗与团队补给"}},{"text":"恢复魂力、治疗与团队补给","italic":false,"color":"gray"}]
tellraw @s {"text":"提示：方向决定武魂池，具体武魂随机；觉醒后不可更改。","italic":false,"color":"dark_gray"}
