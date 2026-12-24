scoreboard players add @s dl_gold 80
give @s minecraft:snowball{CustomModelData:2335,display:{Name:'{"text":"冰火灵液","italic":false,"color":"aqua"}',Lore:['{"text":"冰火两仪眼凝聚的炼药核心材料","italic":false,"color":"gray"}']}} 1
playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.6 1.3
tellraw @s {"text":"【唐门工坊·任务】击败冰火毒蛟：金魂币 ×80、冰火灵液 ×1。","color":"aqua","bold":false,"italic":false}
