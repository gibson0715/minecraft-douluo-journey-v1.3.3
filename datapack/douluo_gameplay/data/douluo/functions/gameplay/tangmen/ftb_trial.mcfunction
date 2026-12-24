scoreboard players add @s dl_gold 50
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚的结晶，锻造与炼药的高级材料","italic":false,"color":"gray"}']}} 2
playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.6 1.3
tellraw @s {"text":"【唐门工坊·任务】通过唐门试炼：金魂币 ×50、魂环结晶 ×2。","color":"gold","bold":false,"italic":false}
