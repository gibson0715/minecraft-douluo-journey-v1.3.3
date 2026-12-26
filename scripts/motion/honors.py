"""Build the journal, one-time cosmetic loot and vanilla-textured 3D item models."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[2]/"mod/src/main/resources"
data=root/"data/douluoui"
book=json.loads((data/"combat.json").read_text(encoding="utf8"))
boss={x["id"]:x for x in book["bosses"]}
def write(p,body):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(body,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
# The stacking silhouette serves as the display-frame miniature.
pieces=[
 ("titan_ape","山岳拳印","brown_terracotta","yellow_terracotta","a5e777a","e66666e","ee666ee"," eeeee ","  aaa  "),
 ("azure_bull_python","天青双角","cyan_terracotta","oxidized_copper","a     a","ae   ea"," eeeee ","  e6e  ","  aea  "),
 ("ice_scorpion","冰碧尾针","prismarine","packed_ice","   ee  ","  a  e ","a6a  a6"," eeeee ","  aaa  "),
 ("deep_sea_whale","鲸心双锤","purple_terracotta","purpur_block"," e   e "," aeaee ","eea6aee"," e6a6e ","a  e  a"),
 ("hu_lie_na","九尾狐火","pink_terracotta","pink_concrete","e  a  e","ae e ea"," aa6aa ","  eee  ","   a   "),
 ("xie_yue","血月双刃","red_terracotta","red_concrete","  ee   "," e  a  ","a  6  a","  a  e ","   ee  "),
 ("yan","熔心火种","red_nether_bricks","orange_concrete","   a   ","  ae a "," aeeea "," ae6ea ","  aaa  "),
 ("gu_rong","龙骨门扉","deepslate_tiles","bone_block_side","  eee  "," ea6ae "," a   a "," e   e ","ea   ae"),
 ("bo_sai_xi","海神潮冠","lapis_block","light_blue_concrete","   e   ","ae e ea"," aaaea ","   a   ","  eae  "),
 ("tang_chen","修罗剑铭","nether_bricks","red_concrete","   e   ","  eae  ","  e6e  ","aaaeaaa","   a   "),
 ("tang_san","银藤锤纹","light_blue_terracotta","prismarine_bricks"," aaaa  "," e66e  ","  aa e ","e  a  e"," eaeae "),
 ("bi_dong","蛛皇冠冕","purple_concrete","magenta_concrete","e  a  e"," aeeea ","eea6aee"," aeeea ","e  a  e"),
 ("tang_hao","昊天碎岳","gray_terracotta","polished_blackstone","  aaa  ","aaeeeaa","ae666ea","   a   ","   a   "),
 ("tangmen_trial","墨问机簧","cut_copper","copper_block","  eae  "," ae ae ","ea 6 ae"," ae ae ","  eae  "),
 ("garden_guardian","冰火莲心","packed_ice","orange_concrete","   e   "," a e a ","eae6aea"," aeaea ","  aaa  ")]
# Each side challenge has its own negative space and inset; the base is shared by the collection.
trial_pieces=[
 ("折腕铁环","gray_terracotta","iron_block","  eee  "," e   e ","ea 6 ae"," aa aa ","  aaa  "),
 ("断枪染沙","red_terracotta","copper_block","     ee","   e6ea","  aea  "," ae a  ","ea     "),
 ("修罗裂纹","red_nether_bricks","red_concrete","  e e  "," e6a6e ","a eae a"," ea6ae ","  aaa  "),
 ("交剪瞳印","orange_terracotta","red_concrete","a     a"," e   e ","  a6a  "," ee ee ","ea   ae"),
 ("魇池凝珠","purple_terracotta","magenta_concrete","   e   ","  e6e  "," ea6ae ","a eee a"," aeaea "),
 ("阎罗令","nether_bricks","red_terracotta"," aeeea "," ea6ae "," e6a6e "," a6a6a ","  eee  "),
 ("炼狱桥锁","orange_concrete","polished_basalt_side","ae   ea","ea a ae"," ee6ee ","  aaa  ","   e   "),
 ("桥心血眸","purple_concrete","pink_concrete","a     a"," ae6ea ","eea6aee"," aeeea ","  a a  "),
 ("镇路阎斧","gray_concrete","orange_concrete","ee a ee","e6eee6e","ea a ae"," e a e ","   a   "),
 ("夜溟残核","nether_wart_block","crying_obsidian","e  a  e","e a6a e"," ea6ae "," ae6ea ","a  e  a"),
 ("虎鲸断鳍","black_concrete","light_blue_concrete","   ee  ","  e a  "," 6  a  ","ea6aaa ","aeeaaae"),
 ("回潮金蹄","light_blue_terracotta","prismarine_bricks","   ea  "," ae6ea ","ae a   ","  ae e ","  eae  "),
 ("落星垂珠","orange_terracotta","pink_concrete","   a   "," aa6aa ","eea6aee","  eae  "," a   a "),
 ("潮歌贝壳","pink_terracotta","quartz_block_top"," e e e ","aeaeaea","eae6eae"," ae6ea ","  aaa  "),
 ("潜影鬼面","purple_concrete","light_blue_terracotta","a     a"," aeeea ","ae6a6ea"," ea6ae ","  e e  "),
 ("贯海矛锋","cyan_terracotta","diamond_block","   e   ","  e6e  "," ee6ee ","e a6a e","   a   "),
 ("蜃楼碎镜","purpur_block","purple_concrete"," eeeea ","ea  6 e","e 6   e","e6   ae"," aeeea "),
 ("苍龙逆鳞","dark_prismarine","oxidized_copper","e  a  e","a e6e a"," ae6ea ","  e6e  ","   a   "),
 ("一炷海光","lapis_block","light_blue_concrete","   6   ","   e   ","a  a  a","ea a ae"," aeeea "),
 ("三灯鲸梦","purple_terracotta","blue_concrete","6  6  6","e  e  e","aea6aea"," aeeea ","   a   ")]
for t,p in zip(book["additional"],trial_pieces,strict=True):
    key=t["scene"]["key"]
    boss[key]=t
    pieces.append((key,*p))
assert len(pieces)==len({p[0] for p in pieces})==35
assert all(len(row)==7 for p in pieces for row in p[4:])
def achievement(key,title,info,icon,parent=None,frame="task",loot=None):
    a={"display":{"icon":{"item":icon},"title":{"text":title},"description":{"text":info},"frame":frame,
                 "show_toast":bool(parent),"announce_to_chat":False,"hidden":False},
       "criteria":{"done":{"trigger":"minecraft:impossible"}}}
    if parent:a["parent"]="douluoui:journal/"+parent
    else:a["display"]["background"]="minecraft:textures/block/deepslate_tiles.png"
    if loot:a["rewards"]={"loot":["douluoui:mementos/"+key]}
    write(data/("advancements/journal/"+key+".json"),a)
achievement("root","魂师行纪","觉醒武魂，记录你的第一段旅程。","minecraft:amethyst_shard")
langs={}
for n,(key,name,main,edge,*rows) in enumerate(pieces):
    item="douluoui:memento_"+key
    boss_name=boss[key]["name"]
    langs["item.douluoui.memento_"+key]=name+" · "+boss_name
    achievement(key,"留影 · "+boss_name,("守满六十秒，收藏「" if boss[key].get("survival") else "首次讨伐成功，收藏「")+name+"」。可放入展示框，无属性加成。",
                item,"root" if n%5==0 else pieces[n-1][0],"goal",True)
    write(data/("loot_tables/mementos/"+key+".json"),
          {"type":"minecraft:advancement_reward","pools":[{"rolls":1,"entries":[{"type":"minecraft:item","name":item}]}]})
    model={"parent":"minecraft:block/block",
           "textures":{"a":"minecraft:block/"+main,"e":"minecraft:block/"+edge,
                       "b":"minecraft:block/polished_blackstone","g":"minecraft:block/gold_block",
                       "6":"minecraft:block/sea_lantern","5":"minecraft:block/gilded_blackstone",
                       "7":"minecraft:block/raw_gold_block","particle":"#e"},
           "display":{"gui":{"rotation":[20,-25,0],"translation":[0,0,0],"scale":[.89,.89,.89]},
                      "fixed":{"rotation":[0,180,0],"translation":[0,0,0],"scale":[1.12,1.12,1.12]},
                      "ground":{"rotation":[0,0,0],"translation":[0,3,0],"scale":[.4,.4,.4]},
                      "firstperson_righthand":{"rotation":[0,155,0],"translation":[3,2,0],"scale":[.58,.58,.58]}},
           "elements":[]}
    def block(a,b,t):
        model["elements"].append({"from":a,"to":b,"faces":{d:{"texture":"#"+t} for d in ["down","up","north","south","west","east"]}})
    block([1,0,4],[15,1.9,12],"b")
    block([1.5,1.9,4.5],[14.5,2.4,11.5],"g")
    block([2,2.4,5],[14,3.3,11],"a")
    block([6.6,3.3,7.2],[9.4,6,8.8],"g")
    for y,row in enumerate(rows):
        for x,t in enumerate(row):
            if t==" ":continue
            dx=1+x*2;dy=12-y*2
            dz=1.7 if t=="6" else 1.2 if t=="a" else .9
            block([dx,dy,8-dz],[dx+2,dy+2,8+dz],t)
    write(root/("assets/douluoui/models/item/memento_"+key+".json"),model)
for loc in ("zh_cn","en_us"):
    lang=root.parents[1]/"client/resources/assets/douluoui/lang"/(loc+".json")
    mapping=json.loads(lang.read_text(encoding="utf8"))
    mapping.update(langs)
    write(lang,mapping)
achievement("return","借力回魂","在攻击接触前精准防御一次。","minecraft:shield","root")
achievement("manifest","真身初显","通过第七魂环显化一次武魂真身。","minecraft:nether_star","return","goal")
achievement("collection","群星留痕","集齐十三位主首领的首胜记录。","douluoui:memento_deep_sea_whale","manifest","challenge")
for w in book["weapons"]:
    i=w["wid"]
    achievement("spirit_%02d"%i,"融会 · "+w["name"],"用"+w["name"]+"积满专属资源，重击命中一次。",
                "minecraft:"+["iron_axe","lightning_rod","blaze_powder","quartz","iron_sword","feather","vine","slime_ball","flint","sunflower","cobweb","ender_pearl","prismarine_crystals","pink_tulip","cooked_porkchop","rabbit_foot"][i-1],
                "root" if i%4==1 else "spirit_%02d"%(i-1))
print("55 advancements and 35 guaranteed keepsakes")
