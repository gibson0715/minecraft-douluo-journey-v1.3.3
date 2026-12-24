tellraw @s {"text":"===== 武魂城档案官 · 沈墨 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"沈墨从卷宗堆里抬起头，推了推眼镜：“小声点，这里隔墙有耳。”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 0..8 run tellraw @s {"text":"“档案库不接待闲人。有调阅令再来。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 9 if entity @s[tag=!dl_story_archive_done] run tellraw @s {"text":"“蚀魂计划的原始卷宗被拆成了三卷，就在档案库四周。先右键找齐三卷，再击退触发的暗哨守卫，然后来找我。”","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 9 if entity @s[tag=dl_story_archive_done] run tellraw @s [{"text":"[请沈墨核对三卷蚀魂卷宗]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 215"},"hoverEvent":{"action":"show_text","contents":{"text":"查出教皇殿内务府与扫地老仆陈伯的线索","italic":false}}}]
execute if score @s dl_story matches 9.. if score @s dl_story_choice1 matches 2 run tellraw @s {"text":"沈墨压低声音：“抄本我收到了。你选武魂殿，也许比选谁都危险。”","color":"aqua","bold":false,"italic":false}
execute if score @s dl_story matches 9.. if score @s dl_story_choice1 matches 2 unless entity @s[tag=dl_gift_story_wuhun] run tellraw @s [{"text":"[领取沈墨的档案库补给]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 230"},"hoverEvent":{"action":"show_text","contents":{"text":"仅选择“寄往武魂城档案库”后可领取","italic":false}}}]
execute if score @s dl_story matches 10.. run tellraw @s {"text":"“陈伯在教皇殿扫地。他什么都知道，只是不说。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 15 run tellraw @s {"text":"“卷宗已经解封。历史会记住今天。”","color":"yellow","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
