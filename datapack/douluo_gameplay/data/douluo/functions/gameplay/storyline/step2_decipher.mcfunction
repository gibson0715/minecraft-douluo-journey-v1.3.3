execute unless score @s dl_story matches 2 run tellraw @s {"text":"霍安：“现在不是说这些的时候。先办好你眼前的事。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 2 if entity @s[tag=!dl_story_letter_shown] run tellraw @s {"text":"霍安接过密函，借着一盏油灯逐行辨认真迹。他的脸色越来越沉。","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 2 if entity @s[tag=!dl_story_letter_shown] run tellraw @s {"text":"“这是‘蚀魂计划’的名单——有人在暗中抽走平民魂师的魂力，再把罪名栽给野魂兽。落款是武魂殿的黑袍内务官，还有天斗城和星斗湖的联络点。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 2 if entity @s[tag=!dl_story_letter_shown] run tellraw @s {"text":"“名单牵连太大，单凭这封信扳不倒他们。先留着命，把该查的都查清。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 2 if entity @s[tag=!dl_story_letter_shown] run tellraw @s {"text":"【任务更新】霍安已解读密函：请在下方选择密函抄本的去向。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 2 if entity @s[tag=!dl_story_letter_shown] run tag @s add dl_story_letter_shown
execute if score @s dl_story matches 2 if score @s dl_story_choice1 matches 0 if entity @s[tag=dl_story_letter_shown] run function douluo:gameplay/storyline/choice1_menu
