kill @e[type=minecraft:snowball,distance=..5,sort=nearest,limit=1]
function douluo:gameplay/items/refund/common_bone_shard
scoreboard players set #cnt dl_tmp 0
execute store result score #cnt dl_tmp run clear @s minecraft:snowball{CustomModelData:2218} 0
execute if score #cnt dl_tmp matches 5.. run clear @s minecraft:snowball{CustomModelData:2218} 5
execute if score #cnt dl_tmp matches 5.. run function douluo:gameplay/items/forge_soulbone
execute if score #cnt dl_tmp matches ..4 run tellraw @s [{"text":"锻造魂骨需要 5 枚魂骨碎片，当前仅有 ","italic":false,"color":"red"},{"score":{"name":"#cnt","objective":"dl_tmp"},"color":"yellow"},{"text":" 枚。","italic":false,"color":"red"}]
