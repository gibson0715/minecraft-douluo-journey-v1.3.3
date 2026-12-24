tag @s add dl_gift_dai_mubai
give @s minecraft:snowball{CustomModelData:2215,display:{Name:'{"text":"疗伤药","italic":false,"color":"red"}',Lore:['{"text":"右键饮下：恢复大量生命并清除中毒与凋零","italic":false,"color":"gray"}']}} 1
playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.6 1.5
tellraw @s {"text":"已领取：领取白虎营疗伤药 ×1","italic":false,"color":"green","bold":true}
