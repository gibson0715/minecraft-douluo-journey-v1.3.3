kill @e[type=minecraft:snowball,distance=..5,sort=nearest,limit=1]
function douluo:gameplay/items/refund/skill_refund
execute if score #cmd dl_tmp matches 3001 run function douluo:gameplay/skills/cast_1
execute if score #cmd dl_tmp matches 3002 run function douluo:gameplay/skills/cast_2
execute if score #cmd dl_tmp matches 3003 run function douluo:gameplay/skills/cast_3
execute if score #cmd dl_tmp matches 3004 run function douluo:gameplay/skills/cast_4
execute if score #cmd dl_tmp matches 3005 run function douluo:gameplay/skills/cast_5
execute if score #cmd dl_tmp matches 3006 run function douluo:gameplay/skills/cast_6
execute if score #cmd dl_tmp matches 3007 run function douluo:gameplay/skills/cast_7
execute if score #cmd dl_tmp matches 3008 run function douluo:gameplay/skills/cast_8
execute if score #cmd dl_tmp matches 3009 run function douluo:gameplay/skills/cast_9
execute if score #cmd dl_tmp matches 3010 run function douluo:gameplay/skills/cast_10
