tellraw @s {"text":"===== 信使 · 阿七 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 0 run tellraw @s {"text":"阿七靠着树干喘着气：“咳……你是谁派来的？先去……找老杰克村长……”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 1 unless entity @s[tag=dl_ch1_done] run tellraw @s {"text":"阿七按住伤口，抬手指向村口老树四周：“树后有人盯梢……先帮我查清血迹、断箭、脚印三处痕迹（","color":"gray","bold":false,"italic":false,"extra":[{"keybind":"key.use"},{"text":"调查），再击退附近的蚀魂哨兵。”"}]}
execute if score @s dl_story matches 1 unless entity @s[tag=dl_ch1_done] run tellraw @s {"text":"【任务】调查村口 3 处线索并击退 3 名蚀魂哨兵，然后回到阿七处接取染血密函。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 1 if entity @s[tag=dl_ch1_done] run tellraw @s {"text":"阿七把染血密函从怀里抽出来，递到你面前。","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 1 if entity @s[tag=dl_ch1_done] run tellraw @s {"text":"“名单上的人，都在诺丁、星斗、天斗和武魂城。去诺丁城找守夜人霍安……”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 1 if entity @s[tag=dl_ch1_done] run tellraw @s [{"text":"[接过染血密函]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 202"},"hoverEvent":{"action":"show_text","contents":{"text":"接过染血密函，进入第二章","italic":false}}}]
execute if score @s dl_story matches 2..14 run tellraw @s {"text":"“诺丁城的霍安认得信上的暗号。还有……小心武魂殿里那些穿白衣的人。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 15 run tellraw @s {"text":"“路走完了？咳……看来我没把信交错人。”","color":"yellow","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
