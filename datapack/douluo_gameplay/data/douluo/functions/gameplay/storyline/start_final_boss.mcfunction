execute unless score @s dl_story matches 12..13 run tellraw @s {"text":"现在还没有到与夜溟决战的时刻。","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 12 if entity @s[tag=!dl_story_shards_done] unless score @s dl_story_shards matches 3.. run tellraw @s {"text":"腥红魂核还未动摇——先在黑市找到并摧毁 3 枚魂核碎片，再回影七处。","color":"red","bold":false,"italic":false}
execute if score @s dl_story matches 12 if score @s dl_story_shards matches 3.. run function douluo:gameplay/storyline/scarlet/enter
execute if score @s dl_story matches 13 if entity @s[tag=!dl_story_boss_fight] run function douluo:gameplay/storyline/scarlet/enter
