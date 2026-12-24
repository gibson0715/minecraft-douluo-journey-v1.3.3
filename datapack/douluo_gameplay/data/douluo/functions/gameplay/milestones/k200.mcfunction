tag @s add dl_k200
advancement grant @s only douluo:gameplay/hunter_200
scoreboard players add @s dl_gold 200
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 10
tellraw @s {"text":"悬赏里程碑：累计击杀 200 名敌人，获得 200 金魂币与 10 魂环结晶。","italic":false,"color":"gold"}
playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.55 1.4
