execute unless score @s dl_story matches 7.. run tellraw @s {"text":"白霜：“等你查到第三章，我们才有合作的必要。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 7.. if entity @s[tag=dl_gift_story_ice] run tellraw @s {"text":"这份礼物已经领取过了。","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 7.. unless entity @s[tag=dl_gift_story_ice] run tellraw @s {"text":"===== 极北雪原斥候·白霜 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 7.. unless entity @s[tag=dl_gift_story_ice] run tellraw @s {"text":"白霜把一包冻得硬邦邦的雪原补给丢给你：“北边冷，别空着肚子赶路。”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 7.. unless entity @s[tag=dl_gift_story_ice] run tellraw @s {"text":"【获得】疗伤药×2、魂力药剂×1","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 7.. unless entity @s[tag=dl_gift_story_ice] run give @s minecraft:snowball{CustomModelData:2215,display:{Name:'{"text":"疗伤药","italic":false,"color":"red"}',Lore:['{"text":"右键饮下：恢复大量生命并清除中毒与凋零","italic":false,"color":"gray"}']}} 2
execute if score @s dl_story matches 7.. unless entity @s[tag=dl_gift_story_ice] run give @s minecraft:snowball{CustomModelData:2214,display:{Name:'{"text":"魂力药剂","italic":false,"color":"aqua"}',Lore:['{"text":"右键饮下：获得 10 点修为（受魂环等级上限限制）","italic":false,"color":"gray"}']}} 1
execute if score @s dl_story matches 7.. unless entity @s[tag=dl_gift_story_ice] run tag @s add dl_gift_story_ice
execute if score @s dl_story matches 7.. unless entity @s[tag=dl_gift_story_ice] run playsound minecraft:entity.experience_orb.pickup master @s ~ ~ ~ 1 1.2
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
