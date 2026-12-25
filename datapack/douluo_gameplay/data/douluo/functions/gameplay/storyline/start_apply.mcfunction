execute unless score @s dl_story matches 0 run function douluo:gameplay/storyline/already_started
execute if score @s dl_story matches 0 run tellraw @s {"text":"===== 旁白 · 第一章·血信 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 0 run tellraw @s {"text":"风雨欲来的夜晚，一封沾血的密函，把自由魂师的命运卷进了武魂殿高墙后的暗流。","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 0 run tellraw @s {"text":"老杰克塞给你一盏风灯：“村口老树下，信使阿七伤得很重。他手里那封信……你得替他送出去。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 0 run tellraw @s {"text":"【任务】前往圣魂村村口老树，找到信使·阿七，接过染血密函。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 0 run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.8 1.1
execute if score @s dl_story matches 0 run title @s title {"text":"第一章 · 血信","color":"gold","bold":true}
execute if score @s dl_story matches 0 run title @s subtitle {"text":"主线《蚀魂暗线》已开启","color":"gray"}
execute if score @s dl_story matches 0 run scoreboard players set @s dl_story_clue 0
execute if score @s dl_story matches 0 run scoreboard players set @s dl_story 1
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
