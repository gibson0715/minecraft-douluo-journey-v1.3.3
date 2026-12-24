tag @s add dl_gift_ma_hongjun
effect give @s minecraft:fire_resistance 120 0 true
playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.6 1.5
tellraw @s {"text":"已领取：借邪火凤凰火种（防火 120 秒）","italic":false,"color":"green","bold":true}
