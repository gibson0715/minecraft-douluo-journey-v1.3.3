tellraw @s {"text":"===== 杀戮密探 · 影七 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"影七戴着宽檐帽，半张脸隐在黑市阴影里：“不该问的别问。”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 0..11 run tellraw @s {"text":"“等你带着该来的消息，再来黑市找我。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 12 run tellraw @s [{"text":"[请影七带路，开启终章决战]","color":"red","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 221"},"hoverEvent":{"action":"show_text","contents":{"text":"面对蚀魂化身·夜溟（500 点生命）","italic":false}}}]
execute if score @s dl_story matches 13 run tellraw @s {"text":"“夜溟就在你身后。活着回来，再谈魂核的归属。”","color":"red","bold":false,"italic":false}
execute if score @s dl_story matches 14 if score @s dl_story_final matches 0 run tellraw @s {"text":"“夜溟已经倒了。腥红魂核就在这儿——决定吧。”","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 14 if score @s dl_story_final matches 0 run function douluo:gameplay/storyline/final_menu
execute if score @s dl_story matches 15 if score @s dl_story_end matches 1 run tellraw @s {"text":"“破晓了。史莱克的人已经在黑市外接应，走吧。”","color":"green","bold":false,"italic":false}
execute if score @s dl_story matches 15 if score @s dl_story_end matches 2 run tellraw @s {"text":"“武魂殿那边我会替你盯着。新序，从今天开始。”","color":"aqua","bold":false,"italic":false}
execute if score @s dl_story matches 15 if score @s dl_story_end matches 3 run tellraw @s {"text":"影七单膝跪地：“修罗新王。血雾听您号令。”","color":"dark_red","bold":false,"italic":false}
execute if score @s dl_story matches 15 if score @s dl_story_end matches 4 run tellraw @s {"text":"“你果然没把魂核交给任何人。自由魂师，后会有期。”","color":"yellow","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
