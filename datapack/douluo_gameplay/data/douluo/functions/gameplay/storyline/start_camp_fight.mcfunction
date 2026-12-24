execute unless score @s dl_story matches 5 run tellraw @s {"text":"现在没有需要清剿的营地。","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 5 if entity @s[tag=dl_story_clear_tag] run tellraw @s {"text":"【营地战】先击败附近的蚀魂卫。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 5 if entity @s[tag=!dl_story_clear_tag] if entity @e[type=!minecraft:player,tag=dl_story_foe,distance=..120] run tellraw @s {"text":"湖畔营地已经有人正在交战，先帮他们解决眼前的蚀魂卫。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 5 if entity @s[tag=!dl_story_clear_tag] unless entity @e[type=!minecraft:player,tag=dl_story_foe,distance=..120] run function douluo:gameplay/storyline/spawn_foes
