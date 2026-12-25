tellraw @s {"text":"===== 唐门守碑人 · 墨问 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"石门后的身影缓缓转身，机关眼泛着冷光：“唐门虽已成废墟，试炼的规矩还在。”","color":"white","bold":false,"italic":false}
execute if score @s dl_tm_story matches 0 run tellraw @s {"text":"“你没有楼高的引荐？先回天斗城工坊街找楼高，接下他的委托再来。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_tm_story matches 1 run tellraw @s {"text":"“既有楼主信物，便按唐门旧例：入试炼场，击败守关机关傀『墨问』（推荐战力 2200），胜者可得唐门绝学与魂骨匣。”","color":"white","bold":false,"italic":false}
execute if score @s dl_tm_story matches 1 run tellraw @s [{"text":"[接受唐门试炼：挑战守关机关傀]","color":"gold","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 138"},"hoverEvent":{"action":"show_text","contents":{"text":"传送至唐门试炼场，挑战 19500 血守关 Boss（推荐战力 2200）","italic":false}}}]
execute if score @s dl_tm_story matches 2 run tellraw @s {"text":"“试炼尚未结束。机关傀还在试炼场等你，击败它再来复命。”","color":"yellow","bold":false,"italic":false}
execute if score @s dl_tm_story matches 2 run tellraw @s [{"text":"[重新进入试炼场]","color":"gold","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 138"},"hoverEvent":{"action":"show_text","contents":{"text":"重置并重新挑战唐门试炼守关者","italic":false}}}]
execute if score @s dl_tm_story matches 3 run tellraw @s {"text":"“试炼已过。去冰火两仪眼药园找独孤博——那里的仙草与药草，才是唐门炼药的根基。”","color":"white","bold":false,"italic":false}
execute if score @s dl_tm_story matches 3 run tellraw @s [{"text":"[前往冰火两仪眼药园]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 139"},"hoverEvent":{"action":"show_text","contents":{"text":"传送至药园西门","italic":false}}}]
execute if score @s dl_tm_story matches 4 run tellraw @s {"text":"“药园守护兽尚在，先去帮独孤博解决它。”","color":"yellow","bold":false,"italic":false}
execute if score @s dl_tm_story matches 5.. run tellraw @s {"text":"“你已得唐门认可。药园药草每 10 分钟可采一轮；魂骨匣、暗器与秘籍皆可在魂师面板→工坊锻造。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_tm_story matches 5.. run tellraw @s [{"text":"[前往冰火两仪眼药园]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 139"},"hoverEvent":{"action":"show_text","contents":{"text":"传送至药园西门","italic":false}}}]
tellraw @s [{"text":"[离开唐门秘境（返回天斗城）]","color":"gray","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 143"},"hoverEvent":{"action":"show_text","contents":{"text":"传送回天斗城工坊街楼高身旁","italic":false}}}]
