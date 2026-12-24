fill -22 -21 -22 22 -21 22 minecraft:prismarine_bricks
fill -20 -21 -20 20 -21 20 minecraft:quartz_block
fill -16 -21 -16 16 -21 16 minecraft:quartz_block
setblock -20 -21 -20 minecraft:sea_lantern
setblock -20 -21 20 minecraft:sea_lantern
setblock -16 -21 -20 minecraft:sea_lantern
setblock -16 -21 20 minecraft:sea_lantern
setblock -12 -21 -20 minecraft:sea_lantern
setblock -12 -21 20 minecraft:sea_lantern
setblock -8 -21 -20 minecraft:sea_lantern
setblock -8 -21 20 minecraft:sea_lantern
setblock -4 -21 -20 minecraft:sea_lantern
setblock -4 -21 20 minecraft:sea_lantern
setblock 0 -21 -20 minecraft:sea_lantern
setblock 0 -21 20 minecraft:sea_lantern
setblock 4 -21 -20 minecraft:sea_lantern
setblock 4 -21 20 minecraft:sea_lantern
setblock 8 -21 -20 minecraft:sea_lantern
setblock 8 -21 20 minecraft:sea_lantern
setblock 12 -21 -20 minecraft:sea_lantern
setblock 12 -21 20 minecraft:sea_lantern
setblock 16 -21 -20 minecraft:sea_lantern
setblock 16 -21 20 minecraft:sea_lantern
setblock 20 -21 -20 minecraft:sea_lantern
setblock 20 -21 20 minecraft:sea_lantern
setblock -20 -21 -16 minecraft:sea_lantern
setblock 20 -21 -16 minecraft:sea_lantern
setblock -20 -21 -12 minecraft:sea_lantern
setblock 20 -21 -12 minecraft:sea_lantern
setblock -20 -21 -8 minecraft:sea_lantern
setblock 20 -21 -8 minecraft:sea_lantern
setblock -20 -21 -4 minecraft:sea_lantern
setblock 20 -21 -4 minecraft:sea_lantern
setblock -20 -21 0 minecraft:sea_lantern
setblock 20 -21 0 minecraft:sea_lantern
setblock -20 -21 4 minecraft:sea_lantern
setblock 20 -21 4 minecraft:sea_lantern
setblock -20 -21 8 minecraft:sea_lantern
setblock 20 -21 8 minecraft:sea_lantern
setblock -20 -21 12 minecraft:sea_lantern
setblock 20 -21 12 minecraft:sea_lantern
setblock -20 -21 16 minecraft:sea_lantern
setblock 20 -21 16 minecraft:sea_lantern
fill -3 -20 -3 3 -20 3 minecraft:prismarine_bricks
fill -2 -19 -2 2 -19 2 minecraft:quartz_block
fill -1 -18 -1 1 -18 1 minecraft:quartz_pillar[axis=y]
setblock -2 -18 -2 minecraft:sea_lantern
setblock 2 -18 -2 minecraft:sea_lantern
setblock -2 -18 2 minecraft:sea_lantern
setblock 2 -18 2 minecraft:sea_lantern
setblock -1 -17 -1 minecraft:prismarine_brick_stairs[facing=south,half=bottom]
setblock 0 -17 0 minecraft:sea_lantern
setblock 1 -17 -1 minecraft:prismarine_brick_stairs[facing=south,half=bottom]
summon minecraft:marker 0 -18 0 {Tags:["dl_sg_altar_marker","dl_sg_decor"]}
summon minecraft:item_display 0 -16.2 0 {Tags:["dl_sg_trident_display","dl_sg_decor"],item:{id:"minecraft:trident",Count:1b},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[2.4f,2.4f,2.4f]},view_range:64.0f}
summon minecraft:text_display 0 -14.2 0 {Tags:["dl_sg_decor","dl_sg_trident_label"],billboard:"center",alignment:"center",default_background:0b,background:0,shadow:1b,see_through:0b,view_range:96.0f,text:'{"text":"海神祭坛 · 海神九考","color":"aqua","bold":true,"extra":[{"text":"\\n海神岛至高传承 · 唯有九考者可开启","color":"white","bold":false}]}'}
fill -1 -20 12 1 -14 12 minecraft:quartz_pillar[axis=y]
setblock -2 -13 12 minecraft:sea_lantern
setblock 2 -13 12 minecraft:sea_lantern
summon minecraft:text_display 0 -13.5 12 {Tags:["dl_sg_decor"],billboard:"center",alignment:"center",default_background:0b,background:0,shadow:1b,see_through:0b,view_range:96.0f,text:'{"text":"海神领域 · 海神九考","color":"aqua","bold":true,"extra":[{"text":"\\n海神岛 · 海神传承试炼之地","color":"gold","bold":false}]}'}
fill -1 -20 -18 1 -20 -16 minecraft:prismarine_bricks
fill 0 -19 -17 0 -13 -17 minecraft:quartz_pillar[axis=y]
setblock 0 -12 -17 minecraft:sea_lantern
summon minecraft:text_display 0 -10.6 -17 {Tags:["dl_sg_decor","dl_sg_pillar_label"],billboard:"center",alignment:"center",default_background:0b,background:0,shadow:1b,see_through:0b,view_range:96.0f,text:'{"text":"海马圣柱·海马斗罗","color":"aqua","bold":true}'}
fill 12 -20 -12 14 -20 -10 minecraft:prismarine_bricks
fill 13 -19 -11 13 -13 -11 minecraft:quartz_pillar[axis=y]
setblock 13 -12 -11 minecraft:sea_lantern
summon minecraft:text_display 13 -10.6 -11 {Tags:["dl_sg_decor","dl_sg_pillar_label"],billboard:"center",alignment:"center",default_background:0b,background:0,shadow:1b,see_through:0b,view_range:96.0f,text:'{"text":"海星圣柱·海星斗罗","color":"aqua","bold":true}'}
fill 16 -20 3 18 -20 5 minecraft:prismarine_bricks
fill 17 -19 4 17 -13 4 minecraft:quartz_pillar[axis=y]
setblock 17 -12 4 minecraft:sea_lantern
summon minecraft:text_display 17 -10.6 4 {Tags:["dl_sg_decor","dl_sg_pillar_label"],billboard:"center",alignment:"center",default_background:0b,background:0,shadow:1b,see_through:0b,view_range:96.0f,text:'{"text":"海女圣柱·海女斗罗","color":"aqua","bold":true}'}
fill 6 -20 14 8 -20 16 minecraft:prismarine_bricks
fill 7 -19 15 7 -13 15 minecraft:quartz_pillar[axis=y]
setblock 7 -12 15 minecraft:sea_lantern
summon minecraft:text_display 7 -10.6 15 {Tags:["dl_sg_decor","dl_sg_pillar_label"],billboard:"center",alignment:"center",default_background:0b,background:0,shadow:1b,see_through:0b,view_range:96.0f,text:'{"text":"海鬼圣柱·海鬼斗罗","color":"aqua","bold":true}'}
fill -8 -20 14 -6 -20 16 minecraft:prismarine_bricks
fill -7 -19 15 -7 -13 15 minecraft:quartz_pillar[axis=y]
setblock -7 -12 15 minecraft:sea_lantern
summon minecraft:text_display -7 -10.6 15 {Tags:["dl_sg_decor","dl_sg_pillar_label"],billboard:"center",alignment:"center",default_background:0b,background:0,shadow:1b,see_through:0b,view_range:96.0f,text:'{"text":"海矛圣柱·海矛斗罗","color":"aqua","bold":true}'}
fill -18 -20 3 -16 -20 5 minecraft:prismarine_bricks
fill -17 -19 4 -17 -13 4 minecraft:quartz_pillar[axis=y]
setblock -17 -12 4 minecraft:sea_lantern
summon minecraft:text_display -17 -10.6 4 {Tags:["dl_sg_decor","dl_sg_pillar_label"],billboard:"center",alignment:"center",default_background:0b,background:0,shadow:1b,see_through:0b,view_range:96.0f,text:'{"text":"海幻圣柱·海幻斗罗","color":"aqua","bold":true}'}
fill -14 -20 -12 -12 -20 -10 minecraft:prismarine_bricks
fill -13 -19 -11 -13 -13 -11 minecraft:quartz_pillar[axis=y]
setblock -13 -12 -11 minecraft:sea_lantern
summon minecraft:text_display -13 -10.6 -11 {Tags:["dl_sg_decor","dl_sg_pillar_label"],billboard:"center",alignment:"center",default_background:0b,background:0,shadow:1b,see_through:0b,view_range:96.0f,text:'{"text":"海龙圣柱·海龙斗罗","color":"aqua","bold":true}'}
fill -32 -21 17 -31 -21 19 minecraft:quartz_block
fill -30 -21 17 -30 -20 19 minecraft:quartz_block
fill -29 -21 17 -29 -19 19 minecraft:quartz_block
fill -28 -21 17 -28 -18 19 minecraft:quartz_block
fill -27 -21 17 -27 -17 19 minecraft:quartz_block
fill -26 -21 17 -26 -16 19 minecraft:quartz_block
fill -25 -21 17 -25 -15 19 minecraft:quartz_block
fill -24 -21 17 -24 -14 19 minecraft:quartz_block
fill -23 -21 17 -23 -13 19 minecraft:quartz_block
fill -22 -21 17 -22 -12 19 minecraft:quartz_block
fill -21 -21 17 -21 -11 19 minecraft:quartz_block
fill -20 -21 17 -20 -10 19 minecraft:quartz_block
fill -19 -21 17 -19 -9 19 minecraft:quartz_block
fill -18 -21 17 -18 -8 19 minecraft:quartz_block
fill -17 -21 17 -17 -7 19 minecraft:quartz_block
fill -16 -21 17 -16 -6 19 minecraft:quartz_block
fill -15 -21 17 -15 -5 19 minecraft:quartz_block
fill -14 -21 17 -14 -4 19 minecraft:quartz_block
fill -13 -21 17 -13 -3 19 minecraft:quartz_block
fill -12 -21 17 -12 -2 19 minecraft:quartz_block
fill -11 -21 17 -11 -1 19 minecraft:quartz_block
fill -10 -21 17 -10 0 19 minecraft:quartz_block
fill -9 -21 17 -9 1 19 minecraft:quartz_block
fill -8 -21 17 -8 2 19 minecraft:quartz_block
fill -7 -21 17 -7 3 19 minecraft:quartz_block
fill -6 -21 17 -6 4 19 minecraft:quartz_block
fill -5 -21 17 -5 5 19 minecraft:quartz_block
fill -4 -21 17 -4 6 19 minecraft:quartz_block
fill -3 -21 17 -3 7 19 minecraft:quartz_block
fill -2 -21 17 -2 8 19 minecraft:quartz_block
fill -1 -21 17 -1 9 19 minecraft:quartz_block
fill 0 -21 17 0 10 19 minecraft:quartz_block
fill 1 -21 17 1 11 19 minecraft:quartz_block
fill 2 -21 17 2 12 19 minecraft:quartz_block
fill 2 12 15 8 12 21 minecraft:quartz_block
setblock 2 13 15 minecraft:sea_lantern
setblock 8 13 15 minecraft:sea_lantern
setblock 2 13 21 minecraft:sea_lantern
setblock 8 13 21 minecraft:sea_lantern
summon minecraft:marker 5 13 18 {Tags:["dl_sg_t1_top","dl_sg_decor"]}
fill -33 -20 21 -31 -20 21 minecraft:prismarine_bricks
summon minecraft:text_display -10 -3.5 16 {Tags:["dl_sg_decor"],billboard:"center",alignment:"center",default_background:0b,background:0,shadow:1b,see_through:0b,view_range:96.0f,text:'{"text":"第一考 · 海神之光","color":"aqua","bold":true,"extra":[{"text":"\\n双倍重力威压 · 登上333级重压天梯","color":"white","bold":false}]}'}
fill -59 -20 -4 -33 -20 -4 minecraft:prismarine_bricks
fill -59 -20 10 -33 -20 10 minecraft:prismarine_bricks
fill -59 -20 -4 -59 -20 10 minecraft:prismarine_bricks
fill -33 -20 -4 -33 -20 10 minecraft:prismarine_bricks
fill -64 -20 -3 -60 -20 9 minecraft:prismarine_bricks
fill -32 -20 -3 -28 -20 9 minecraft:prismarine_bricks
fill -58 -20 -3 -34 -19 9 minecraft:water
summon minecraft:marker -30 -19 3 {Tags:["dl_sg_t2_end","dl_sg_decor"]}
summon minecraft:text_display -46 -11.5 3 {Tags:["dl_sg_decor"],billboard:"center",alignment:"center",default_background:0b,background:0,shadow:1b,see_through:0b,view_range:96.0f,text:'{"text":"第二考 · 环形封锁","color":"aqua","bold":true,"extra":[{"text":"\\n穿越环形海 · 不可伤害十万年魔魂大白鲨","color":"white","bold":false}]}'}
fill -6 -20 -42 6 -20 -30 minecraft:prismarine_bricks
fill -5 -20 -41 5 -20 -31 minecraft:quartz_block
fill 0 -19 -36 0 -14 -36 minecraft:quartz_pillar[axis=y]
setblock 0 -13 -36 minecraft:sea_lantern
summon minecraft:marker 0 -19 -36 {Tags:["dl_sg_t3_pillar","dl_sg_decor"]}
summon minecraft:text_display 0 -12 -36 {Tags:["dl_sg_decor"],billboard:"center",alignment:"center",default_background:0b,background:0,shadow:1b,see_through:0b,view_range:96.0f,text:'{"text":"第三考 · 潮汐炼体","color":"aqua","bold":true,"extra":[{"text":"\\n沉银柱上承受潮汐冲刷 · 坚持 60 秒","color":"white","bold":false}]}'}
fill 23 -20 -13 49 -20 13 minecraft:prismarine_bricks
fill 25 -20 -11 47 -20 11 minecraft:quartz_block
setblock 25 -20 -11 minecraft:sea_lantern
setblock 47 -20 -11 minecraft:sea_lantern
setblock 25 -20 11 minecraft:sea_lantern
setblock 47 -20 11 minecraft:sea_lantern
summon minecraft:text_display 36 -13 -12 {Tags:["dl_sg_decor"],billboard:"center",alignment:"center",default_background:0b,background:0,shadow:1b,see_through:0b,view_range:96.0f,text:'{"text":"第四考 · 巅峰鲨鲸之战","color":"aqua","bold":true,"extra":[{"text":"\\n协助魔魂大白鲨 · 斩杀邪魔虎鲸王","color":"white","bold":false}]}'}
fill -50 -20 -42 -22 -20 -14 minecraft:prismarine_bricks
fill -48 -20 -40 -24 -20 -16 minecraft:quartz_block
setblock -48 -20 -40 minecraft:sea_lantern
setblock -24 -20 -40 minecraft:sea_lantern
setblock -48 -20 -16 minecraft:sea_lantern
setblock -24 -20 -16 minecraft:sea_lantern
summon minecraft:text_display -36 -13 -13.5 {Tags:["dl_sg_decor"],billboard:"center",alignment:"center",default_background:0b,background:0,shadow:1b,see_through:0b,view_range:96.0f,text:'{"text":"第六考 · 坚持一炷香","color":"aqua","bold":true,"extra":[{"text":"\\n在波塞西的攻击下坚持 60 秒","color":"white","bold":false}]}'}
fill -14 -20 27 14 -20 27 minecraft:prismarine_bricks
fill -14 -20 45 14 -20 45 minecraft:prismarine_bricks
fill -14 -20 27 -14 -20 45 minecraft:prismarine_bricks
fill 14 -20 27 14 -20 45 minecraft:prismarine_bricks
fill -6 -20 46 6 -20 50 minecraft:prismarine_bricks
fill -13 -20 28 13 -19 44 minecraft:water
summon minecraft:text_display 0 -11.5 36 {Tags:["dl_sg_decor"],billboard:"center",alignment:"center",default_background:0b,background:0,shadow:1b,see_through:0b,view_range:96.0f,text:'{"text":"第八考 · 九环·全魂骨·复活陪伴者","color":"aqua","bold":true,"extra":[{"text":"\\n斩杀深海魔鲸王 · 复活陪伴者小舞","color":"white","bold":false}]}'}
summon minecraft:marker 0 -20 0 {Tags:["dl_sg_realm_built_v36"]}
