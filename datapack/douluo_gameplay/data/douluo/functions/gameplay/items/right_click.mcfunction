scoreboard players set #cmd dl_tmp 0
execute store result score #cmd dl_tmp run data get entity @e[type=minecraft:snowball,distance=..5,sort=nearest,limit=1] Item.tag.CustomModelData
scoreboard players set @s dl_rc 0
execute if score #cmd dl_tmp matches 1001..1016 run function douluo:gameplay/items/rc_mark
execute if score #cmd dl_tmp matches 2101..2105 run function douluo:gameplay/items/rc_ring
execute if score #cmd dl_tmp matches 2201..2203 run function douluo:gameplay/items/rc_keep
execute if score #cmd dl_tmp matches 2210 run function douluo:gameplay/items/rc_awaken
execute if score #cmd dl_tmp matches 2211 run function douluo:gameplay/items/rc_badge
execute if score #cmd dl_tmp matches 2213 run function douluo:gameplay/items/rc_storage
execute if score #cmd dl_tmp matches 2214 run function douluo:gameplay/items/rc_power
execute if score #cmd dl_tmp matches 2215 run function douluo:gameplay/items/rc_heal
execute if score #cmd dl_tmp matches 2216 run function douluo:gameplay/items/rc_antidote
execute if score #cmd dl_tmp matches 2217 run function douluo:gameplay/items/rc_keep
execute if score #cmd dl_tmp matches 2219 run function douluo:gameplay/items/rc_bolt
execute if score #cmd dl_tmp matches 2220 run function douluo:gameplay/items/rc_herb
execute if score #cmd dl_tmp matches 3001..3010 run function douluo:gameplay/items/rc_skill
execute if score #cmd dl_tmp matches 2218 run function douluo:gameplay/items/rc_bone_shard
execute if score #cmd dl_tmp matches 2221 run function douluo:gameplay/items/rc_bounty
execute if score #cmd dl_tmp matches 2222 run function douluo:gameplay/items/rc_soulbone
