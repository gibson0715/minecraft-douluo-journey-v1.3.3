forceload add 1137 -3007
forceload add 1154 -2986
execute in douluo:slaughter_city run forceload add -42 320
execute in douluo:slaughter_city run forceload add 44 -1250
execute in minecraft:overworld run kill @e[type=minecraft:villager,tag=shalu_bartender_old]
execute in minecraft:overworld run kill @e[type=minecraft:villager,tag=shalu_bartender]
execute in minecraft:overworld run setblock 1154 88 -2986 minecraft:oak_sign[rotation=0,waterlogged=false]
execute in minecraft:overworld run data merge block 1154 88 -2986 {Text1:'{"text":"血腥玛丽酒馆","color":"dark_red","bold":true,"italic":false}',Text2:'{"text":"饮下一杯血腥玛丽","color":"gray","bold":false,"italic":false}',Text3:'{"text":"推开杀戮之都的大门","color":"gray","bold":false,"italic":false}',Text4:'{"text":"—— 酒馆就在门内 ——","color":"dark_gray","bold":false,"italic":false}'}
execute in minecraft:overworld run setblock 1146 88 -2986 minecraft:oak_sign[rotation=0,waterlogged=false]
execute in minecraft:overworld run data merge block 1146 88 -2986 {front_text:{messages:['{"text":"▶ 玩法提示","color":"dark_red","bold":true,"italic":false}','{"text":"靠近酒馆老板","color":"gray","bold":false,"italic":false}','{"text":"用 1 枚金魂币换血腥玛丽","color":"gray","bold":false,"italic":false}','{"text":"在酒馆内饮下即可入城","color":"dark_gray","bold":false,"italic":false}'],color:"black",has_glowing_text:0b},back_text:{messages:['','','',''],color:"black",has_glowing_text:0b},is_waxed:0b}
execute in douluo:slaughter_city run setblock -42 40 320 minecraft:command_block[facing=east,conditional=false]
execute in douluo:slaughter_city run data merge block -42 40 320 {Command:"execute as @p at @s run function douluo:shalu/leave"}
execute in douluo:slaughter_city run setblock -41 40 320 minecraft:polished_blackstone_button[face=wall,facing=east,powered=false]
execute in douluo:slaughter_city run setblock -38 40 322 minecraft:oak_sign[rotation=12,waterlogged=false]
execute in douluo:slaughter_city run data merge block -38 40 322 {Text1:'{"text":"归 途 血 门","color":"dark_red","bold":true,"italic":false}',Text2:'{"text":"右键红色按钮","color":"gray","bold":false,"italic":false}',Text3:'{"text":"返回杀戮之都小镇","color":"gray","bold":false,"italic":false}',Text4:'{"text":"离开杀戮之都","color":"dark_gray","bold":false,"italic":false}'}
execute in douluo:slaughter_city run setblock 44 18 -1250 minecraft:command_block[facing=west,conditional=false]
execute in douluo:slaughter_city run data merge block 44 18 -1250 {Command:"execute as @p at @s run function douluo:shalu/leave"}
execute in douluo:slaughter_city run setblock 43 18 -1250 minecraft:polished_blackstone_button[face=wall,facing=west,powered=false]
execute in douluo:slaughter_city run setblock 39 18 -1248 minecraft:oak_sign[rotation=12,waterlogged=false]
execute in douluo:slaughter_city run data merge block 39 18 -1248 {Text1:'{"text":"杀 神 归 途","color":"dark_red","bold":true,"italic":false}',Text2:'{"text":"穿过地狱路者","color":"gray","bold":false,"italic":false}',Text3:'{"text":"可由此重返人间","color":"gray","bold":false,"italic":false}',Text4:'{"text":"右键红色按钮","color":"dark_gray","bold":false,"italic":false}'}
