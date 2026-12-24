tellraw @s {"text":"===== 杀戮密探 · 影七 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"影七戴着宽檐帽，半张脸隐在黑市阴影里：“不该问的别问。”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 0..11 run tellraw @s {"text":"“等你带着该来的消息，再来黑市找我。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 12 unless entity @s[tag=dl_story_shards_done] unless score @s dl_story_shards matches 3.. run tellraw @s {"text":"“夜溟的化身藏在黑市深处。想进腥红祭坛，先毁掉散落黑市的三枚魂核碎片——红色晶块就是，右键摧毁它们。”","color":"red","bold":false,"italic":false}
execute if score @s dl_story matches 12 unless entity @s[tag=dl_story_shards_done] unless score @s dl_story_shards matches 3.. run tellraw @s {"text":"【任务】在黑市摧毁 3 枚魂核碎片（右键交互），完成后回影七处进入「腥红祭坛」。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 12 if entity @s[tag=dl_story_shards_done] run tellraw @s [{"text":"[请影七开启腥红祭坛，挑战夜溟三阶段]","color":"red","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 221"},"hoverEvent":{"action":"show_text","contents":{"text":"进入独立副本「腥红祭坛」，面对三阶段蚀魂化身·夜溟（2400 生命）","italic":false}}}]
execute if score @s dl_story matches 13 run tellraw @s [{"text":"[返回腥红祭坛，继续讨伐夜溟]","color":"red","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 221"},"hoverEvent":{"action":"show_text","contents":{"text":"重新进入独立副本「腥红祭坛」","italic":false}}}]
execute if score @s dl_story matches 14 if score @s dl_story_final matches 0 run tellraw @s {"text":"“夜溟已经倒了。腥红魂核就在这儿——决定吧。”","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 14 if score @s dl_story_final matches 0 run function douluo:gameplay/storyline/final_menu
execute if score @s dl_story matches 15 if score @s dl_story_end matches 1 run tellraw @s {"text":"“破晓了。史莱克的人已经在黑市外接应，走吧。”","color":"green","bold":false,"italic":false}
execute if score @s dl_story matches 15 if score @s dl_story_end matches 2 run tellraw @s {"text":"“武魂殿那边我会替你盯着。新序，从今天开始。”","color":"aqua","bold":false,"italic":false}
execute if score @s dl_story matches 15 if score @s dl_story_end matches 3 run tellraw @s {"text":"影七单膝跪地：“修罗新王。血雾听您号令。”","color":"dark_red","bold":false,"italic":false}
execute if score @s dl_story matches 15 if score @s dl_story_end matches 4 run tellraw @s {"text":"“你果然没把魂核交给任何人。自由魂师，后会有期。”","color":"yellow","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
