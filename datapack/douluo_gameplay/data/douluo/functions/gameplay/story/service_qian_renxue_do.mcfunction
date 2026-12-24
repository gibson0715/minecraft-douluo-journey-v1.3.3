tag @s add dl_gift_qian_renxue
give @s minecraft:snowball{CustomModelData:2214,display:{Name:'{"text":"魂力药剂","italic":false,"color":"aqua"}',Lore:['{"text":"右键饮下：获得 10 点修为（受魂环等级上限限制）","italic":false,"color":"gray"}']}} 1
playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.6 1.5
tellraw @s {"text":"已领取：收下天使圣物（魂力药剂 ×1）","italic":false,"color":"green","bold":true}
