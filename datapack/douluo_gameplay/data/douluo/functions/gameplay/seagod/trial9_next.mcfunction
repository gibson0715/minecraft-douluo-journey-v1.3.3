execute unless score @s dl_seagod matches 9 run return 0
execute unless dimension douluo:seagod_realm run tellraw @s {"text":"请先回到海神领域，再继续七情考验。","color":"yellow","italic":false}
execute if dimension douluo:seagod_realm run scoreboard players add @s dl_seagod_p 1
execute if score @s dl_seagod_p matches 7.. run function douluo:gameplay/seagod/pass
execute if score @s dl_seagod matches 9 if score @s dl_seagod_p matches ..6 if dimension douluo:seagod_realm run function douluo:gameplay/seagod/trial9_show
