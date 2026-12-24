# V1.3.3 第三批：老存档已继承海神神位的玩家，自动把旧版下界合金海神神装替换为新版 seagod 自定义神装（只执行一次）
clear @s minecraft:netherite_helmet{display:{Name:'{"text":"海神神装·海神头冠","italic":false,"color":"aqua","bold":true}'}} 1
clear @s minecraft:netherite_chestplate{display:{Name:'{"text":"海神神装·海神胸铠","italic":false,"color":"aqua","bold":true}'}} 1
clear @s minecraft:netherite_leggings{display:{Name:'{"text":"海神神装·海神腿甲","italic":false,"color":"aqua","bold":true}'}} 1
clear @s minecraft:netherite_boots{display:{Name:'{"text":"海神神装·海神战靴","italic":false,"color":"aqua","bold":true}'}} 1
give @s douluo:seagod_helmet{display:{Name:'{"text":"海神神装·海神头冠","italic":false,"color":"aqua","bold":true}'},Enchantments:[{id:"minecraft:protection",lvl:5s},{id:"minecraft:unbreaking",lvl:5s},{id:"minecraft:mending",lvl:1s}],HideFlags:127} 1
give @s douluo:seagod_chestplate{display:{Name:'{"text":"海神神装·海神胸铠","italic":false,"color":"aqua","bold":true}'},Enchantments:[{id:"minecraft:protection",lvl:5s},{id:"minecraft:unbreaking",lvl:5s},{id:"minecraft:mending",lvl:1s}],HideFlags:127} 1
give @s douluo:seagod_leggings{display:{Name:'{"text":"海神神装·海神腿甲","italic":false,"color":"aqua","bold":true}'},Enchantments:[{id:"minecraft:protection",lvl:5s},{id:"minecraft:unbreaking",lvl:5s},{id:"minecraft:mending",lvl:1s}],HideFlags:127} 1
give @s douluo:seagod_boots{display:{Name:'{"text":"海神神装·海神战靴","italic":false,"color":"aqua","bold":true}'},Enchantments:[{id:"minecraft:protection",lvl:5s},{id:"minecraft:unbreaking",lvl:5s},{id:"minecraft:mending",lvl:1s}],HideFlags:127} 1
tag @s add dl_sg_armor_v2
tellraw @s {"text":"【海神神装】你的海神神装已升级为全新的海神专属外观（深海青蓝甲身 + 鎏金海神纹章）。","italic":false,"color":"aqua"}