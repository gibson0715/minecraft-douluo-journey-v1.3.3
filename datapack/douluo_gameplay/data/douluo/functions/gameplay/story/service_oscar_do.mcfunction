tag @s add dl_gift_oscar
give @s minecraft:snowball{CustomModelData:2215,display:{Name:'{"text":"疗伤药","italic":false,"color":"red"}',Lore:['{"text":"右键饮下：恢复大量生命并清除中毒与凋零","italic":false,"color":"gray"}']}} 2
playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.6 1.5
tellraw @s {"text":"已领取：领取奥斯卡特制恢复香肠（疗伤药 ×2）","italic":false,"color":"green","bold":true}
