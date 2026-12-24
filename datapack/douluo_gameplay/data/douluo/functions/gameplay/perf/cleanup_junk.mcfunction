# V1.3.3 第三批：主世界自然杂物定时清理（每 5 秒一次，仅清理掉落物，不碰玩家背包/箱子）
# 毁灭树木/树叶自然衰减会持续产生大量树苗、树枝、种子；超过 10 秒仍未拾取的直接清理，避免 5000+ 掉落物堆积导致回到主世界卡顿
# v133c 修正：实体选择器的 nbt={Age:200s..} 不支持数值区间（会导致永远匹配不到、清理失效），
# 改为 data get 读取掉落物 Age 存入实体临时计分板 dl_item_age / dl_item_keep，再按分数区间 kill。
# 1) 树苗 / 树枝 / 种子 / 雪球 / 睡莲 / 花：Age >= 200 tick（10 秒）
execute in minecraft:overworld as @e[type=minecraft:item,nbt={Item:{id:"minecraft:oak_sapling"}}] store result score @s dl_item_age run data get entity @s Age
execute in minecraft:overworld as @e[type=minecraft:item,nbt={Item:{id:"minecraft:spruce_sapling"}}] store result score @s dl_item_age run data get entity @s Age
execute in minecraft:overworld as @e[type=minecraft:item,nbt={Item:{id:"minecraft:birch_sapling"}}] store result score @s dl_item_age run data get entity @s Age
execute in minecraft:overworld as @e[type=minecraft:item,nbt={Item:{id:"minecraft:jungle_sapling"}}] store result score @s dl_item_age run data get entity @s Age
execute in minecraft:overworld as @e[type=minecraft:item,nbt={Item:{id:"minecraft:acacia_sapling"}}] store result score @s dl_item_age run data get entity @s Age
execute in minecraft:overworld as @e[type=minecraft:item,nbt={Item:{id:"minecraft:dark_oak_sapling"}}] store result score @s dl_item_age run data get entity @s Age
execute in minecraft:overworld as @e[type=minecraft:item,nbt={Item:{id:"minecraft:cherry_sapling"}}] store result score @s dl_item_age run data get entity @s Age
execute in minecraft:overworld as @e[type=minecraft:item,nbt={Item:{id:"twigs:twig"}}] store result score @s dl_item_age run data get entity @s Age
execute in minecraft:overworld as @e[type=minecraft:item,nbt={Item:{id:"minecraft:wheat_seeds"}}] store result score @s dl_item_age run data get entity @s Age
execute in minecraft:overworld as @e[type=minecraft:item,nbt={Item:{id:"minecraft:snowball"}}] store result score @s dl_item_age run data get entity @s Age
execute in minecraft:overworld as @e[type=minecraft:item,nbt={Item:{id:"minecraft:lily_pad"}}] store result score @s dl_item_age run data get entity @s Age
execute in minecraft:overworld as @e[type=minecraft:item,nbt={Item:{id:"minecraft:dandelion"}}] store result score @s dl_item_age run data get entity @s Age
execute in minecraft:overworld as @e[type=minecraft:item,nbt={Item:{id:"minecraft:poppy"}}] store result score @s dl_item_age run data get entity @s Age
execute in minecraft:overworld as @e[type=minecraft:item,scores={dl_item_age=200..}] run kill @s
# 2) 苹果 / 羽毛稍保留久一点（Age >= 1200 tick，60 秒），仍避免长期堆积
execute in minecraft:overworld as @e[type=minecraft:item,nbt={Item:{id:"minecraft:apple"}}] store result score @s dl_item_keep run data get entity @s Age
execute in minecraft:overworld as @e[type=minecraft:item,nbt={Item:{id:"minecraft:feather"}}] store result score @s dl_item_keep run data get entity @s Age
execute in minecraft:overworld as @e[type=minecraft:item,scores={dl_item_keep=1200..}] run kill @s