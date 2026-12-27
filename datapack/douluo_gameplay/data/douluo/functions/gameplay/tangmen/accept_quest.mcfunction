scoreboard players set @s dl_tm_story 1
advancement grant @s only douluo:gameplay/tangmen/quest
give @s minecraft:snowball{CustomModelData:2320,display:{Name:'{"text":"唐门·秘境令","italic":false,"color":"yellow"}',Lore:['{"text":"右键传送至唐门秘境（不消耗）","italic":false,"color":"gray"}']}} 1
give @s minecraft:snowball{CustomModelData:2330,display:{Name:'{"text":"普通药草","italic":false,"color":"green"}',Lore:['{"text":"冰火两仪眼药园采集的炼药基础材料","italic":false,"color":"gray"}']}} 4
give @s minecraft:snowball{CustomModelData:2335,display:{Name:'{"text":"冰火灵液","italic":false,"color":"aqua"}',Lore:['{"text":"冰火两仪眼凝聚的炼药核心材料","italic":false,"color":"gray"}']}} 1
scoreboard players add @s dl_gold 30
playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.7 1.2
tellraw @s {"text":"【唐门工坊】已接下楼高的委托：获得「唐门·秘境令」、普通药草 ×4、冰火灵液 ×1、金魂币 ×30。","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"提示：手持秘境令","color":"yellow","bold":false,"italic":false,"extra":[{"keybind":"key.use"},{"text":"进入唐门秘境；按 "},{"keybind":"key.douluoui.panel"},{"text":" → 工坊/魂骨 可使用新系统。"}]}
