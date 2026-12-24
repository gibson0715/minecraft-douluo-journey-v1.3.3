tag @s add dl_gift_yu_xiaogang
give @s minecraft:snowball{CustomModelData:2214,display:{Name:'{"text":"魂力药剂","italic":false,"color":"aqua"}',Lore:['{"text":"右键饮下：获得 10 点修为（受魂环等级上限限制）","italic":false,"color":"gray"}']}} 1
playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.6 1.5
tellraw @s {"text":"已领取：领取大师的理论补贴（魂力药剂 ×1）","italic":false,"color":"green","bold":true}
