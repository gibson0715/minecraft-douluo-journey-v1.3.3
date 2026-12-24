execute unless score @s dl_seagod matches 9 run return 0
tellraw @s {"text":"【七情考验】心之试炼","color":"aqua","bold":true,"italic":false}
execute if score @s dl_seagod_p matches 0 run tellraw @s {"text":"第 1 / 7 情 · 喜：至亲重聚、登临绝顶之喜，是否令你沉溺其中？","color":"a","bold":true,"italic":false}
execute if score @s dl_seagod_p matches 0 run tellraw @s [{"text":"【直面喜】继续","color":"aqua","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/seagod/trial9_next"},"hoverEvent":{"action":"show_text","contents":{"text":"直面此情，继续七情考验","italic":false}}}]
execute if score @s dl_seagod_p matches 1 run tellraw @s {"text":"第 2 / 7 情 · 怒：武魂殿血仇、挚爱献祭之怒，是否令你失控？","color":"c","bold":true,"italic":false}
execute if score @s dl_seagod_p matches 1 run tellraw @s [{"text":"【直面怒】继续","color":"aqua","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/seagod/trial9_next"},"hoverEvent":{"action":"show_text","contents":{"text":"直面此情，继续七情考验","italic":false}}}]
execute if score @s dl_seagod_p matches 2 run tellraw @s {"text":"第 3 / 7 情 · 哀：小舞献祭、同伴离别之哀，是否令你沉沦？","color":"9","bold":true,"italic":false}
execute if score @s dl_seagod_p matches 2 run tellraw @s [{"text":"【直面哀】继续","color":"aqua","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/seagod/trial9_next"},"hoverEvent":{"action":"show_text","contents":{"text":"直面此情，继续七情考验","italic":false}}}]
execute if score @s dl_seagod_p matches 3 run tellraw @s {"text":"第 4 / 7 情 · 惧：死亡与失去之惧，是否令你后退？","color":"8","bold":true,"italic":false}
execute if score @s dl_seagod_p matches 3 run tellraw @s [{"text":"【直面惧】继续","color":"aqua","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/seagod/trial9_next"},"hoverEvent":{"action":"show_text","contents":{"text":"直面此情，继续七情考验","italic":false}}}]
execute if score @s dl_seagod_p matches 4 run tellraw @s {"text":"第 5 / 7 情 · 爱：父母、师长、爱人与同伴之爱，是否令你牵绊？","color":"d","bold":true,"italic":false}
execute if score @s dl_seagod_p matches 4 run tellraw @s [{"text":"【直面爱】继续","color":"aqua","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/seagod/trial9_next"},"hoverEvent":{"action":"show_text","contents":{"text":"直面此情，继续七情考验","italic":false}}}]
execute if score @s dl_seagod_p matches 5 run tellraw @s {"text":"第 6 / 7 情 · 恶：世间恶意与仇恨之恶，是否令你同流？","color":"4","bold":true,"italic":false}
execute if score @s dl_seagod_p matches 5 run tellraw @s [{"text":"【直面恶】继续","color":"aqua","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/seagod/trial9_next"},"hoverEvent":{"action":"show_text","contents":{"text":"直面此情，继续七情考验","italic":false}}}]
execute if score @s dl_seagod_p matches 6 run tellraw @s {"text":"第 7 / 7 情 · 欲：成神之欲、权柄之欲，是否令你迷失？","color":"6","bold":true,"italic":false}
execute if score @s dl_seagod_p matches 6 run tellraw @s [{"text":"【直面欲】继续","color":"aqua","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/seagod/trial9_next"},"hoverEvent":{"action":"show_text","contents":{"text":"直面此情，继续七情考验","italic":false}}}]
