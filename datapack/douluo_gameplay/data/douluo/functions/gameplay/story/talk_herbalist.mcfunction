tellraw @s {"text":"===== 星斗采药姑娘 · 阿萝 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"阿萝把沾着露水的药草放进竹篓：“星斗大森林的药材最近都带着股怪味。”","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 0..2 run tellraw @s {"text":"“你有事就去湖边找石伯。别在林子边缘乱转，夜里不太平。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 3 run tellraw @s [{"text":"[听阿萝讲星斗湖的异常]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 207"},"hoverEvent":{"action":"show_text","contents":{"text":"了解星斗湖畔的黑袍人，前往石伯处","italic":false}}}]
execute if score @s dl_story matches 4..6 run tellraw @s {"text":"“石伯就在湖边，他认得那些人的脚印。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 7.. run tellraw @s {"text":"“星斗湖边的黑井封住了，水又清了。谢谢你。”","color":"green","bold":false,"italic":false}
execute if score @s dl_story matches 15 run tellraw @s {"text":"“你身上的血腥味淡了，药草味倒是多了。挺好。”","color":"yellow","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
