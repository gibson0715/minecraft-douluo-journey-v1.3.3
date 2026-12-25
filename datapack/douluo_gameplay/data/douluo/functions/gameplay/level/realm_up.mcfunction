playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.8 1.0
execute if score @s dl_realm matches 1 run tellraw @s {"text":"★ 境界突破 · 魂师！","italic":false,"color":"gold","bold":true}
execute if score @s dl_realm matches 1 run title @s subtitle {"text":"境界突破 · 魂师","italic":false,"color":"gold"}
execute if score @s dl_realm matches 2 run tellraw @s {"text":"★ 境界突破 · 大魂师！","italic":false,"color":"gold","bold":true}
execute if score @s dl_realm matches 2 run title @s subtitle {"text":"境界突破 · 大魂师","italic":false,"color":"gold"}
execute if score @s dl_realm matches 3 run tellraw @s {"text":"★ 境界突破 · 魂尊！","italic":false,"color":"gold","bold":true}
execute if score @s dl_realm matches 3 run title @s subtitle {"text":"境界突破 · 魂尊","italic":false,"color":"gold"}
execute if score @s dl_realm matches 4 run tellraw @s {"text":"★ 境界突破 · 魂宗！","italic":false,"color":"gold","bold":true}
execute if score @s dl_realm matches 4 run title @s subtitle {"text":"境界突破 · 魂宗","italic":false,"color":"gold"}
execute if score @s dl_realm matches 5 run tellraw @s {"text":"★ 境界突破 · 魂王！","italic":false,"color":"gold","bold":true}
execute if score @s dl_realm matches 5 run title @s subtitle {"text":"境界突破 · 魂王","italic":false,"color":"gold"}
execute if score @s dl_realm matches 6 run tellraw @s {"text":"★ 境界突破 · 魂帝！","italic":false,"color":"gold","bold":true}
execute if score @s dl_realm matches 6 run title @s subtitle {"text":"境界突破 · 魂帝","italic":false,"color":"gold"}
execute if score @s dl_realm matches 7 run tellraw @s {"text":"★ 境界突破 · 魂圣！","italic":false,"color":"gold","bold":true}
execute if score @s dl_realm matches 7 run title @s subtitle {"text":"境界突破 · 魂圣","italic":false,"color":"gold"}
execute if score @s dl_realm matches 8 run tellraw @s {"text":"★ 境界突破 · 魂斗罗！","italic":false,"color":"gold","bold":true}
execute if score @s dl_realm matches 8 run title @s subtitle {"text":"境界突破 · 魂斗罗","italic":false,"color":"gold"}
execute if score @s dl_realm matches 9 run tellraw @s {"text":"★ 境界突破 · 封号斗罗！","italic":false,"color":"gold","bold":true}
execute if score @s dl_realm matches 9 run title @s subtitle {"text":"境界突破 · 封号斗罗","italic":false,"color":"gold"}
execute if score @s dl_realm matches 10 run tellraw @s {"text":"★ 境界突破 · 百级成神！","italic":false,"color":"gold","bold":true}
execute if score @s dl_realm matches 10 run title @s subtitle {"text":"境界突破 · 百级成神","italic":false,"color":"gold"}
execute if score @s dl_realm matches 1.. run title @s title {"text":"突 破","italic":false,"color":"gold","bold":true}
title @s times 8 40 15
