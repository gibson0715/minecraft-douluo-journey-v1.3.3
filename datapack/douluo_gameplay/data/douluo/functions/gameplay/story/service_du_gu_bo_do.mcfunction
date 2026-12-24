tag @s add dl_gift_du_gu_bo
give @s minecraft:snowball{CustomModelData:2216,display:{Name:'{"text":"解毒剂","italic":false,"color":"green"}',Lore:['{"text":"右键饮下：清除中毒、反胃与虚弱，并获得短暂再生","italic":false,"color":"gray"}']}} 2
playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.6 1.5
tellraw @s {"text":"已领取：领取独孤博的解毒剂 ×2","italic":false,"color":"green","bold":true}
