# Triggered once by on_load. The teleport pack supplies shalu_y, independent of gameplay.
# Visit only the five chunks containing signs or exits. Legacy bartender cleanup is local to the NPC.
execute if score #sh_done shalu_y matches 1 run return 0
scoreboard players add #sh_step shalu_y 0
scoreboard players operation #sh_idx shalu_y = #sh_step shalu_y
scoreboard players add #sh_wait shalu_y 1
scoreboard players set #sh_ready shalu_y 0
scoreboard players set #sh_ok shalu_y 0

# 1 / 5
execute if score #sh_idx shalu_y matches 0 in minecraft:overworld if loaded 1154 88 -2986 run scoreboard players set #sh_ready shalu_y 1
execute if score #sh_idx shalu_y matches 0 in minecraft:overworld if score #sh_ready shalu_y matches 0 if score #sh_wait shalu_y matches 1 store success score #sh_owned shalu_y run forceload add 1154 -2986
execute if score #sh_idx shalu_y matches 0 in minecraft:overworld if score #sh_ready shalu_y matches 1 unless block 1154 88 -2986 minecraft:oak_sign run setblock 1154 88 -2986 minecraft:oak_sign[rotation=0,waterlogged=false]
execute if score #sh_idx shalu_y matches 0 in minecraft:overworld if score #sh_ready shalu_y matches 1 run data merge block 1154 88 -2986 {front_text:{messages:['{"text":"血腥玛丽酒馆","color":"dark_red","italic":false,"bold":true}','{"text":"饮下一杯血腥玛丽","color":"gray","italic":false}','{"text":"推开杀戮之都大门","color":"gray","italic":false}','{"text":"酒馆就在门内","color":"dark_gray","italic":false}'],color:"black",has_glowing_text:0b},back_text:{messages:['{"text":"血腥玛丽酒馆","color":"dark_red","italic":false,"bold":true}','{"text":"饮下一杯血腥玛丽","color":"gray","italic":false}','{"text":"推开杀戮之都大门","color":"gray","italic":false}','{"text":"酒馆就在门内","color":"dark_gray","italic":false}'],color:"black",has_glowing_text:0b}}
execute if score #sh_idx shalu_y matches 0 in minecraft:overworld if score #sh_ready shalu_y matches 1 if block 1154 88 -2986 minecraft:oak_sign run scoreboard players set #sh_ok shalu_y 1
execute if score #sh_idx shalu_y matches 0 in minecraft:overworld if score #sh_owned shalu_y matches 1 if score #sh_ok shalu_y matches 1 run forceload remove 1154 -2986
execute if score #sh_idx shalu_y matches 0 in minecraft:overworld if score #sh_owned shalu_y matches 1 if score #sh_ok shalu_y matches 0 if score #sh_wait shalu_y matches 40.. run forceload remove 1154 -2986

# 2 / 5
execute if score #sh_idx shalu_y matches 1 in minecraft:overworld if loaded 1146 88 -2986 run scoreboard players set #sh_ready shalu_y 1
execute if score #sh_idx shalu_y matches 1 in minecraft:overworld if score #sh_ready shalu_y matches 0 if score #sh_wait shalu_y matches 1 store success score #sh_owned shalu_y run forceload add 1146 -2986
execute if score #sh_idx shalu_y matches 1 in minecraft:overworld if score #sh_ready shalu_y matches 1 unless block 1146 88 -2986 minecraft:oak_sign run setblock 1146 88 -2986 minecraft:oak_sign[rotation=0,waterlogged=false]
execute if score #sh_idx shalu_y matches 1 in minecraft:overworld if score #sh_ready shalu_y matches 1 run data merge block 1146 88 -2986 {front_text:{messages:['{"text":"▶ 玩法提示","color":"dark_red","italic":false,"bold":true}','{"text":"靠近酒馆老板","color":"gray","italic":false}','{"text":"支付一枚金魂币","color":"gray","italic":false}','{"text":"在酒馆内饮下入城","color":"dark_gray","italic":false}'],color:"black",has_glowing_text:0b},back_text:{messages:['{"text":"▶ 玩法提示","color":"dark_red","italic":false,"bold":true}','{"text":"靠近酒馆老板","color":"gray","italic":false}','{"text":"支付一枚金魂币","color":"gray","italic":false}','{"text":"在酒馆内饮下入城","color":"dark_gray","italic":false}'],color:"black",has_glowing_text:0b}}
execute if score #sh_idx shalu_y matches 1 in minecraft:overworld if score #sh_ready shalu_y matches 1 if block 1146 88 -2986 minecraft:oak_sign run scoreboard players set #sh_ok shalu_y 1
execute if score #sh_idx shalu_y matches 1 in minecraft:overworld if score #sh_owned shalu_y matches 1 if score #sh_ok shalu_y matches 1 run forceload remove 1146 -2986
execute if score #sh_idx shalu_y matches 1 in minecraft:overworld if score #sh_owned shalu_y matches 1 if score #sh_ok shalu_y matches 0 if score #sh_wait shalu_y matches 40.. run forceload remove 1146 -2986

# 3 / 5
execute if score #sh_idx shalu_y matches 2 in douluo:slaughter_city if loaded -42 40 320 run scoreboard players set #sh_ready shalu_y 1
execute if score #sh_idx shalu_y matches 2 in douluo:slaughter_city if score #sh_ready shalu_y matches 0 if score #sh_wait shalu_y matches 1 store success score #sh_owned shalu_y run forceload add -42 320
execute if score #sh_idx shalu_y matches 2 in douluo:slaughter_city if score #sh_ready shalu_y matches 1 unless block -42 40 320 minecraft:command_block run setblock -42 40 320 minecraft:command_block[facing=east,conditional=false]
execute if score #sh_idx shalu_y matches 2 in douluo:slaughter_city if score #sh_ready shalu_y matches 1 run data merge block -42 40 320 {Command:"execute as @p at @s run function douluo:shalu/leave"}
execute if score #sh_idx shalu_y matches 2 in douluo:slaughter_city if score #sh_ready shalu_y matches 1 unless block -41 40 320 minecraft:polished_blackstone_button run setblock -41 40 320 minecraft:polished_blackstone_button[face=wall,facing=east,powered=false]
execute if score #sh_idx shalu_y matches 2 in douluo:slaughter_city if score #sh_ready shalu_y matches 1 unless block -38 40 322 minecraft:oak_sign run setblock -38 40 322 minecraft:oak_sign[rotation=12,waterlogged=false]
execute if score #sh_idx shalu_y matches 2 in douluo:slaughter_city if score #sh_ready shalu_y matches 1 run data merge block -38 40 322 {front_text:{messages:['{"text":"归 途 血 门","color":"dark_red","italic":false,"bold":true}','{"text":"右键黑石按钮","color":"gray","italic":false}','{"text":"返回杀戮之都小镇","color":"gray","italic":false}','{"text":"离开杀戮之都","color":"dark_gray","italic":false}'],color:"black",has_glowing_text:0b},back_text:{messages:['{"text":"归 途 血 门","color":"dark_red","italic":false,"bold":true}','{"text":"右键黑石按钮","color":"gray","italic":false}','{"text":"返回杀戮之都小镇","color":"gray","italic":false}','{"text":"离开杀戮之都","color":"dark_gray","italic":false}'],color:"black",has_glowing_text:0b}}
execute if score #sh_idx shalu_y matches 2 in douluo:slaughter_city if score #sh_ready shalu_y matches 1 if block -42 40 320 minecraft:command_block if block -41 40 320 minecraft:polished_blackstone_button if block -38 40 322 minecraft:oak_sign run scoreboard players set #sh_ok shalu_y 1
execute if score #sh_idx shalu_y matches 2 in douluo:slaughter_city if score #sh_owned shalu_y matches 1 if score #sh_ok shalu_y matches 1 run forceload remove -42 320
execute if score #sh_idx shalu_y matches 2 in douluo:slaughter_city if score #sh_owned shalu_y matches 1 if score #sh_ok shalu_y matches 0 if score #sh_wait shalu_y matches 40.. run forceload remove -42 320

# 4 / 5
execute if score #sh_idx shalu_y matches 3 in douluo:slaughter_city if loaded 44 18 -1250 run scoreboard players set #sh_ready shalu_y 1
execute if score #sh_idx shalu_y matches 3 in douluo:slaughter_city if score #sh_ready shalu_y matches 0 if score #sh_wait shalu_y matches 1 store success score #sh_owned shalu_y run forceload add 44 -1250
execute if score #sh_idx shalu_y matches 3 in douluo:slaughter_city if score #sh_ready shalu_y matches 1 unless block 44 18 -1250 minecraft:command_block run setblock 44 18 -1250 minecraft:command_block[facing=west,conditional=false]
execute if score #sh_idx shalu_y matches 3 in douluo:slaughter_city if score #sh_ready shalu_y matches 1 run data merge block 44 18 -1250 {Command:"execute as @p at @s run function douluo:shalu/leave"}
execute if score #sh_idx shalu_y matches 3 in douluo:slaughter_city if score #sh_ready shalu_y matches 1 unless block 43 18 -1250 minecraft:polished_blackstone_button run setblock 43 18 -1250 minecraft:polished_blackstone_button[face=wall,facing=west,powered=false]
execute if score #sh_idx shalu_y matches 3 in douluo:slaughter_city if score #sh_ready shalu_y matches 1 if block 44 18 -1250 minecraft:command_block if block 43 18 -1250 minecraft:polished_blackstone_button run scoreboard players set #sh_ok shalu_y 1
execute if score #sh_idx shalu_y matches 3 in douluo:slaughter_city if score #sh_owned shalu_y matches 1 if score #sh_ok shalu_y matches 1 run forceload remove 44 -1250
execute if score #sh_idx shalu_y matches 3 in douluo:slaughter_city if score #sh_owned shalu_y matches 1 if score #sh_ok shalu_y matches 0 if score #sh_wait shalu_y matches 40.. run forceload remove 44 -1250

# 5 / 5
execute if score #sh_idx shalu_y matches 4 in douluo:slaughter_city if loaded 39 18 -1248 run scoreboard players set #sh_ready shalu_y 1
execute if score #sh_idx shalu_y matches 4 in douluo:slaughter_city if score #sh_ready shalu_y matches 0 if score #sh_wait shalu_y matches 1 store success score #sh_owned shalu_y run forceload add 39 -1248
execute if score #sh_idx shalu_y matches 4 in douluo:slaughter_city if score #sh_ready shalu_y matches 1 unless block 39 18 -1248 minecraft:oak_sign run setblock 39 18 -1248 minecraft:oak_sign[rotation=12,waterlogged=false]
execute if score #sh_idx shalu_y matches 4 in douluo:slaughter_city if score #sh_ready shalu_y matches 1 run data merge block 39 18 -1248 {front_text:{messages:['{"text":"杀 神 归 途","color":"dark_red","italic":false,"bold":true}','{"text":"穿过地狱路者","color":"gray","italic":false}','{"text":"可由此重返人间","color":"gray","italic":false}','{"text":"右键黑石按钮","color":"dark_gray","italic":false}'],color:"black",has_glowing_text:0b},back_text:{messages:['{"text":"杀 神 归 途","color":"dark_red","italic":false,"bold":true}','{"text":"穿过地狱路者","color":"gray","italic":false}','{"text":"可由此重返人间","color":"gray","italic":false}','{"text":"右键黑石按钮","color":"dark_gray","italic":false}'],color:"black",has_glowing_text:0b}}
execute if score #sh_idx shalu_y matches 4 in douluo:slaughter_city if score #sh_ready shalu_y matches 1 if block 39 18 -1248 minecraft:oak_sign run scoreboard players set #sh_ok shalu_y 1
execute if score #sh_idx shalu_y matches 4 in douluo:slaughter_city if score #sh_owned shalu_y matches 1 if score #sh_ok shalu_y matches 1 run forceload remove 39 -1248
execute if score #sh_idx shalu_y matches 4 in douluo:slaughter_city if score #sh_owned shalu_y matches 1 if score #sh_ok shalu_y matches 0 if score #sh_wait shalu_y matches 40.. run forceload remove 39 -1248

# A missing sign must not stall the other exits. Retry a failed installation on the next load.
execute if score #sh_ok shalu_y matches 0 if score #sh_wait shalu_y matches 40.. run scoreboard players set #sh_failure shalu_y 1
execute if score #sh_wait shalu_y matches 40.. run scoreboard players set #sh_ok shalu_y 1
execute if score #sh_ok shalu_y matches 1 run scoreboard players set #sh_owned shalu_y 0
execute if score #sh_ok shalu_y matches 1 run scoreboard players set #sh_wait shalu_y 0
execute if score #sh_ok shalu_y matches 1 run scoreboard players add #sh_step shalu_y 1
execute if score #sh_step shalu_y matches ..4 run schedule function douluo:shalu/setup 3t replace
execute if score #sh_step shalu_y matches 5 unless score #sh_failure shalu_y matches 1 run scoreboard players set #sh_done shalu_y 1
execute if score #sh_step shalu_y matches 5 run scoreboard players set #sh_failure shalu_y 0
execute if score #sh_step shalu_y matches 5 run scoreboard players set #sh_step shalu_y 0
