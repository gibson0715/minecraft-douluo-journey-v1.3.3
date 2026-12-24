scoreboard players set @s dl_joined 1
scoreboard players set @s dl_power 1
scoreboard players set @s dl_realm 0
scoreboard players set @s dl_awakened 0
scoreboard players set @s dl_rings 0
scoreboard players set @s dl_cap 10
scoreboard players set @s dl_exp 0
scoreboard players set @s dl_exp_need 24
scoreboard players set @s dl_exp_cfg 412
scoreboard players set @s dl_wuhun 0
scoreboard players set @s dl_direction 0
scoreboard players set @s dl_shalu_kills 0
scoreboard players set @s dl_visited 0
scoreboard players set @s dl_rc 0
scoreboard players set @s dl_tmp_q 0
scoreboard players set @s dl_cd_meditate 0
scoreboard players set @s dl_cd_possess 0
scoreboard players set @s dl_cd_true 0
scoreboard players set @s dl_cd_skill1 0
scoreboard players set @s dl_cd_skill2 0
scoreboard players set @s dl_cd_skill3 0
scoreboard players set @s dl_cd_skill4 0
scoreboard players set @s dl_cd_skill5 0
scoreboard players set @s dl_cd_skill6 0
scoreboard players set @s dl_cd_skill7 0
scoreboard players set @s dl_cd_skill8 0
scoreboard players set @s dl_cd_skill9 0
scoreboard players set @s dl_cd_skill10 0
scoreboard players set @s dl_possess_time 0
scoreboard players set @s dl_zhen_time 0
scoreboard players set @s dl_trigger 0
scoreboard players set @s dl_mana_regen 0
scoreboard players set @s dl_xtg 0
scoreboard players set @s dl_tang_san_defeated 0
scoreboard players operation @s dl_pvp_prev = @s dl_pvp_kills
scoreboard players set @s dl_pvp_delta 0
scoreboard players add #next_pid dl_tmp 1
execute if score #next_pid dl_tmp matches 9.. run scoreboard players set #next_pid dl_tmp 1
scoreboard players operation @s dl_pid = #next_pid dl_tmp
tag @s remove dl_slot_1
tag @s remove dl_slot_2
tag @s remove dl_slot_3
tag @s remove dl_slot_4
tag @s remove dl_slot_5
tag @s remove dl_slot_6
tag @s remove dl_slot_7
tag @s remove dl_slot_8
execute if score @s dl_pid matches 1 run tag @s add dl_slot_1
execute if score @s dl_pid matches 2 run tag @s add dl_slot_2
execute if score @s dl_pid matches 3 run tag @s add dl_slot_3
execute if score @s dl_pid matches 4 run tag @s add dl_slot_4
execute if score @s dl_pid matches 5 run tag @s add dl_slot_5
execute if score @s dl_pid matches 6 run tag @s add dl_slot_6
execute if score @s dl_pid matches 7 run tag @s add dl_slot_7
execute if score @s dl_pid matches 8 run tag @s add dl_slot_8
advancement grant @s only douluo:gameplay/first_join
give @s ftbquests:book 1
give @s minecraft:snowball{CustomModelData:2210,display:{Name:'{"text":"武魂觉醒石","italic":false,"color":"aqua"}',Lore:['{"text":"右键使用：选择武魂方向后随机觉醒","italic":false,"color":"gray"}','{"text":"出生地：圣魂村","italic":false,"color":"gray"}']}} 1
playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.7 1.0
tellraw @s {"text":"【斗罗大陆】欢迎来到圣魂村，你的魂师生涯由此开始。","italic":false,"color":"gold","bold":true}
tellraw @s [{"text":"① 右键 ","italic":false,"color":"gray"},{"text":"任务书","italic":false,"color":"gold","bold":true},{"text":" 打开（或按 L）；② 右键 ","italic":false,"color":"gray"},{"text":"武魂觉醒石","italic":false,"color":"aqua"},{"text":" 选择方向并觉醒武魂。","italic":false,"color":"gray"}]
tellraw @s [{"text":"觉醒后按 ","italic":false,"color":"yellow"},{"text":"C","italic":false,"color":"gold","bold":true},{"text":" 打开魂师面板；按 ","italic":false,"color":"yellow"},{"text":"G","italic":false,"color":"gold","bold":true},{"text":" 一键召唤武魂/开启魂环；数字键 ","italic":false,"color":"yellow"},{"text":"1~9、0","italic":false,"color":"gold","bold":true},{"text":" 释放魂技，长按 ","italic":false,"color":"yellow"},{"text":"R","italic":false,"color":"gold","bold":true},{"text":" 呼出左侧魂技栏。","italic":false,"color":"gray"}]
tellraw @s [{"text":"遇到问题可点击 ","italic":false,"color":"gray"},{"text":"[玩法帮助]","color":"yellow","bold":true,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 13"},"hoverEvent":{"action":"show_text","contents":"点击查看魂师玩法帮助"}}]
title @s title {"text":"斗 罗 大 陆","italic":false,"color":"gold","bold":true}
title @s subtitle {"text":"圣魂村 · 武魂觉醒","italic":false,"color":"gray"}
title @s times 10 60 20
# v36_seagod_join_begin
scoreboard players set @s dl_seagod 0
scoreboard players set @s dl_seagod_affinity 0
scoreboard players set @s dl_seagod_p 0
scoreboard players set @s dl_seagod_t 0
scoreboard players set @s dl_seagod_stage 0
scoreboard players set @s dl_god 0
# v36_seagod_join_end
