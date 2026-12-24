kill @e[type=minecraft:snowball,distance=..5,sort=nearest,limit=1]
function douluo:gameplay/items/refund/common_badge
execute if score @s dl_sneak_flag matches 1 run function douluo:gameplay/panel/use
execute unless score @s dl_sneak_flag matches 1 run function douluo:gameplay/meditate/use
