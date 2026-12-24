tellraw @s {"text":"===== 影七 · 魂核的归属 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"腥红魂核悬浮在你与影七之间，映得整条黑市巷道一片暗红。","color":"white","bold":false,"italic":false}
tellraw @s [{"text":"[摧毁魂核——让蚀魂计划彻底终结]","color":"green","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 223"},"hoverEvent":{"action":"show_text","contents":{"text":"最终选择①：摧毁（结局取决于你此前选择的道路）","italic":false}}}]
tellraw @s [{"text":"[吸收魂核——把力量握在自己手中]","color":"red","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 224"},"hoverEvent":{"action":"show_text","contents":{"text":"最终选择②：吸收（进入结局③修罗新王）","italic":false}}}]
tellraw @s [{"text":"[封印魂核——把它交给海神岛的海灯镇压]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 225"},"hoverEvent":{"action":"show_text","contents":{"text":"最终选择③：封印（进入结局④自由之魂）","italic":false}}}]
tellraw @s {"text":"最终选择不可更改，请慎重。","color":"dark_gray","bold":false,"italic":false}
