tag @s add dl_k50
advancement grant @s only douluo:gameplay/hunter_50
scoreboard players add @s dl_gold 50
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 3
tellraw @s {"text":"悬赏里程碑：累计击杀 50 名敌人，获得 50 金魂币与 3 魂环结晶。","italic":false,"color":"green"}
playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.55 1.4
