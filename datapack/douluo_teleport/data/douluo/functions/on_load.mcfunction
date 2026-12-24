tellraw @a {"text":"【斗罗大陆】世界已加载！地标传送：/function douluo:help ｜ 杀戮之都玩法：/function douluo:shalu/help","color":"gold"}
scoreboard objectives add shalu_y dummy
scoreboard players set #shalu_init global 0
schedule function douluo:shalu/setup 20t replace
