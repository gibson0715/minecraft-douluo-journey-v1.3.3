# 唐门剧情按钮动作路由（dl_trigger 136/138/139/141/142/143）
execute if score @s dl_trigger matches 136 if score @s dl_tm_story matches 0 run function douluo:gameplay/tangmen/accept_quest
execute if score @s dl_trigger matches 136 if score @s dl_tm_story matches 1.. run tellraw @s {"text":"你已接下楼高的委托：手持「唐门·秘境令」","color":"gray","bold":false,"italic":false,"extra":[{"keybind":"key.use"},{"text":"进入唐门秘境，在遗址正门内找守碑人墨问。"}]}
execute if score @s dl_trigger matches 138 unless score @s dl_tm_story matches 1.. run tellraw @s {"text":"需先在天斗城工坊街找楼高接下委托。","color":"red","bold":false,"italic":false}
execute if score @s dl_trigger matches 138 if score @s dl_tm_story matches 1.. run function douluo:gameplay/tangmen/start_trial
execute if score @s dl_trigger matches 139 unless score @s dl_tm_story matches 3.. run tellraw @s {"text":"需先通过唐门试炼，守碑人才会放行药园。","color":"red","bold":false,"italic":false}
execute if score @s dl_trigger matches 139 if score @s dl_tm_story matches 3.. run function douluo:gameplay/tangmen/go_garden
execute if score @s dl_trigger matches 141 unless score @s dl_tm_story matches 3.. run tellraw @s {"text":"需先通过唐门试炼，独孤博才允许你挑战守护兽。","color":"red","bold":false,"italic":false}
execute if score @s dl_trigger matches 141 if score @s dl_tm_story matches 3.. run function douluo:gameplay/tangmen/start_garden
execute if score @s dl_trigger matches 142 unless score @s dl_tm_story matches 5.. run tellraw @s {"text":"需先击败药园守护兽，药园才会向你开放。","color":"red","bold":false,"italic":false}
execute if score @s dl_trigger matches 142 if score @s dl_tm_story matches 5.. if score @s dl_tm_harvest matches 1.. run tellraw @s [{"text":"药草正在生长，还需 ","color":"gray"},{"score":{"name":"@s","objective":"dl_tm_harvest"},"color":"yellow"},{"text":" 秒才能再次采集。","color":"gray"}]
execute if score @s dl_trigger matches 142 if score @s dl_tm_story matches 5.. if score @s dl_tm_harvest matches ..0 run function douluo:gameplay/tangmen/harvest_ok
execute if score @s dl_trigger matches 143 run function douluo:gameplay/tangmen/leave_realm
