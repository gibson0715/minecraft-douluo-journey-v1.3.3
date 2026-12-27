tellraw @s {"text":"===== 魂导器阁主 · 墨衡 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"“魂导器，夺天地之造化。在下墨衡，星罗城魂导器阁主。空间存储类魂导器能内辟乾坤，替你多背二十格、乃至一百格的行囊。”","color":"white","italic":false}
tellraw @s {"text":"“魂导器珍稀，五档明码标价：明月囊一千、乾坤袋一千八、百宝锦囊两千八、瀚海乾坤囊三千八、二十四桥明月夜五千金魂币。整个斗罗大陆，只有我墨衡这间阁里卖。”","color":"yellow","italic":false}
tellraw @s [{"text":"[打开魂导器阁 · 魂导器商城]","color":"gold","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/douluo_shop tools"},"hoverEvent":{"action":"show_text","contents":{"text":"打开商城 UI：五档空间存储魂导器可选，支持批量选择数量购买","italic":false}}}]
tellraw @s {"text":"（安装：在人物背包界面（","color":"gray","italic":false,"extra":[{"keybind":"key.inventory"},{"text":"）左侧的魂导器槽位左键点击安装，只能安装一个；左键已安装的槽位打开存储空间，右键槽位卸下）"}]}
