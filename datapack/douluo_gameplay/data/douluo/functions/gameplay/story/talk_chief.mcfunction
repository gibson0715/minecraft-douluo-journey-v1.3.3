tellraw @s {"text":"===== 圣魂村村长 · 老杰克 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"老杰克把风灯挂在门檐下：“孩子，外面风大，进屋喝口热水再走吧。”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 0 run tellraw @s {"text":"“村口老树下那个叫阿七的年轻人伤得不轻，怀里死死抱着半封染血的信。他要找信得过的人。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 0 run tellraw @s [{"text":"[询问村口的外乡人（开启主线）]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 200"},"hoverEvent":{"action":"show_text","contents":{"text":"开启主线《蚀魂暗线》第一章","italic":false}}}]
execute if score @s dl_story matches 1 run tellraw @s {"text":"“阿七就在村口老树下。快去吧，那封信拖不得。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 2..14 run tellraw @s {"text":"“你带着的那封血信，是全村人用命换来的。别辜负它。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 15 run tellraw @s {"text":"“无论你走了多远，圣魂村永远给你留着一盏灯。”","color":"yellow","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
