scoreboard players set @s dl_tmp_q 0
playsound douluo:ring_absorb master @a ~ ~ ~ 1.0 1.0
douluo_scene ring_bloom
tellraw @s [{"text":"◈ 魂环吸收成功！当前魂环数：","italic":false,"color":"light_purple","bold":true},{"score":{"name":"@s","objective":"dl_rings"},"color":"gold"},{"text":" / 9","italic":false,"color":"gray"}]
title @s title {"text":"魂环吸收","italic":false,"color":"light_purple","bold":true}
title @s subtitle {"text":"魂力奔涌，实力暴涨","italic":false,"color":"gray"}
title @s times 8 40 15
