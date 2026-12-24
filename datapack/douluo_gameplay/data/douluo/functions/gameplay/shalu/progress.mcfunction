tellraw @s [{"text":"◈ 地狱杀戮场战绩：","italic":false,"color":"gold"},{"score":{"name":"@s","objective":"dl_shalu_kills"},"color":"yellow"},{"text":" / 100 胜","italic":false,"color":"gray"}]
tellraw @s {"text":"计分规则：初级·血奴 +1 胜｜中级·血斗士 +5 胜｜高级·血修罗 +10 胜｜地狱场主截杀 +15 / +20 / +25 胜；PvP 击杀玩家 +1 胜。","italic":false,"color":"gray"}
tellraw @s {"text":"里程碑：首胜(1) / 10 / 30 / 50 / 70 / 90 胜各有奖励；30、60、90 胜后会触发「地狱场主」截杀，击败可获厚赏。","italic":false,"color":"gray"}
execute if entity @s[tag=dl_hundred] run tellraw @s {"text":"你已达成百胜·杀神并获得杀神领域，可前往杀神祭坛与唐晨对话挑战。","italic":false,"color":"dark_red","bold":true}
