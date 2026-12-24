tag @s add dl_story_shards_done
scoreboard players set @s dl_story_shards 3
playsound minecraft:block.respawn_anchor.deplete master @s ~ ~ ~ 1 0.8
title @s title {"text":"三枚魂核碎片已毁","color":"dark_red","bold":true,"italic":false}
title @s subtitle {"text":"回到影七处，进入独立副本「腥红祭坛」","color":"gold","italic":false}
title @s times 8 50 14
tellraw @s {"text":"【终章·腥红之核】黑市里的三枚魂核碎片尽数崩毁，影七已找到祭坛入口——回去找他进入「腥红祭坛」。","color":"red","bold":false,"italic":false}
