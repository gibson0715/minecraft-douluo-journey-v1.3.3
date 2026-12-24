scoreboard players set #v35_has dl_tmp 0
execute if score @s dl_gold matches 1.. run scoreboard players set #v35_has dl_tmp 1
execute if score #v35_has dl_tmp matches 1 run scoreboard players remove @s dl_gold 1
execute if score #v35_has dl_tmp matches 1 run give @s minecraft:potion{Potion:"minecraft:water",display:{Name:'{"text":"血腥玛丽","color":"dark_red","bold":true,"italic":false}',Lore:['{"text":"在杀戮之都小镇的血腥玛丽酒馆内饮下","color":"gray","italic":false}','{"text":"便会被拉入杀戮之都的维度","color":"dark_gray","italic":false}']},CustomPotionColor:7274520,CustomPotionEffects:[{Id:24b,Amplifier:0b,Duration:80,ShowParticles:0b}]} 1
execute if score #v35_has dl_tmp matches 1 run playsound minecraft:entity.experience_orb.pickup master @s ~ ~ ~ 1 1.2
tellraw @s {"text":"===== 血腥玛丽酒馆 =====","color":"dark_red","bold":true,"italic":false}
execute if score #v35_has dl_tmp matches 1 run tellraw @s {"text":"血玛丽把一杯暗红的酒推到你面前：“一杯血腥玛丽，收你 1 枚金魂币。”","color":"white","bold":false,"italic":false}
execute if score #v35_has dl_tmp matches 1 run tellraw @s {"text":"【获得】血腥玛丽 ×1（在酒馆内饮下即可进入杀戮之都）","color":"yellow","bold":false,"italic":false}
execute if score #v35_has dl_tmp matches 0 run tellraw @s {"text":"你身上的金魂币不够。血腥玛丽 1 枚金魂币一杯。","color":"red","bold":false,"italic":false}
execute if score #v35_has dl_tmp matches 0 run tellraw @s {"text":"（金魂币是大陆流通货币，可通过悬赏、商队与剧情奖励获得。）","color":"gray","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
