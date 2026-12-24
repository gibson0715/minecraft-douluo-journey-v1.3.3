scoreboard players set @s dl_bounty_done 0
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 3
tellraw @s {"text":"【悬赏达人】累计完成 5 次悬赏，额外奖励 3 枚魂环结晶！","italic":false,"color":"gold","bold":true}
playsound douluo:true_body master @s ~ ~ ~ 0.6 1.4
