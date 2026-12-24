tellraw @s {"text":"===== 万宝商会掌柜 · 钱通 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"“客官是魂师吧？在下钱通，天斗城万宝商会掌柜。跑矿挖井下苦力的事交给旁人，您只要备好金魂币，矿石、金属、宝石、药草、魂环结晶、魂骨碎片，我军商会一应俱全。”","color":"white","italic":false}
tellraw @s {"text":"“金魂币不必成袋背着——全大陆的钱庄都已鉴印，您只要看一眼右上角金币栏的余额，买多少直接从里头扣。”","color":"yellow","italic":false}
tellraw @s [{"text":"[打开万宝商会 · 材料商城]","color":"gold","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/douluo_shop mats"},"hoverEvent":{"action":"show_text","contents":{"text":"打开商城 UI：左侧选择商品，右侧调整购买数量（-10/-1/+1/+10/+64/最大/重置），金魂币不足会提示","italic":false}}}]
tellraw @s {"text":"（温馨提示：右上角金币栏显示当前金魂币余额；商城购买同样支持批量选择数量）","color":"gray","italic":false}
