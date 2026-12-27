"""Offline inspection of a generated map copy. The schematic projects real voxels as cubes."""
import re
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from build import Site, routes, SITES
from support import connected
from summit import verify_road


def colour(name):
    for pattern, rgb in [
        ("air|^grass$|wall_torch|flower_pot|chain|fence|ladder", "000000"),
        ("sea_lantern|pearlescent|verdant","dcffff"),("lantern|ochre|glowstone|shroomlight","ffdf90"),
        ("gilded_blackstone","815033"),("gold|yellow","f7bb4f"),("dark_prismarine","246769"),
        ("prismarine|cyan","4cafac"),("blue|lapis","305598"),("red_nether","6b2636"),
        ("red","ad3440"),("amethyst|purple","935eaa"),("black|anvil|smithing|deepslate","383344"),
        ("iron","aaaec0"),("quartz_pillar","eee9dc"),("marble_brick","c4cbc8"),
        ("limestone","c8bca1"),("marble|quartz|snow","efe8d8"),
        ("grass_block|green|leaves|fern","51835a"),("pink","ce8094"),
        ("dark_oak|bookshelf","70442f"),("spruce|stripped","9c673e"),
        ("oak|planks|cartography|crafting","c19363"),("stone|brick","8d8986"),
        ("glass|ice|water","81bed4"),("dirt","9c7353")]:
        if re.search(pattern,name):
            return list(bytes.fromhex(rgb))
    return [143,110,90]


def render(site, origin, aim, width=480, height=270):
    # Perspective DDA. The volume is y,z,x. Colours are schematic, not resource textures.
    cmap = np.array([colour(b) for b in site.palette],dtype="float32")
    vol = site.volume.transpose(2,0,1)
    cam = np.array(origin,dtype="float32")
    fwd = np.array(aim,dtype="float32")-cam
    cam += (80.5,16,80.5)
    fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd,[0,1,0])
    right /= np.linalg.norm(right)
    up = np.cross(right,fwd)
    img = np.full((height*width,3), [168,199,220],dtype=np.uint8)
    for st in range(0,len(img),15000):
        idx = np.arange(st,min(len(img),st+15000))
        dy,dx = np.divmod(idx,width)
        rays = (fwd+((dx+.5-width/2)[:,None]*right-(dy+.5-height/2)[:,None]*up)/(.53*width)).astype("float32")
        delta = np.sign(rays).astype("int32")
        step = 1/np.maximum(np.abs(rays),1e-6)
        pos = np.tile(np.floor(cam).astype("int32"),(len(idx),1))
        dt = np.where(delta>0,1-(cam-pos),cam-pos)*step
        for _ in range(140):
            if not len(idx):
                break
            i = np.arange(len(idx))
            ax = dt.argmin(axis=1)
            dist = dt[i,ax]
            pos[i,ax] += delta[i,ax]
            dt[i,ax] += step[i,ax]
            live = ((pos>=0)&(pos<vol.shape)).all(axis=1)
            value = vol[tuple(pos.clip(0,np.array(vol.shape)-1).T)]
            hit = live & (cmap[value,0]>0)
            if hit.any():
                d = dist[hit,None]
                local = (cam+rays[hit]*d)%1
                face = ax[hit]
                texture = np.minimum(local,1-local)
                texture[np.arange(len(face)),face] = 1
                shade = np.where(texture.min(axis=1)<.017,.83,1.0)
                shade *= np.array([.72,1.00,.90])[face]
                shade *= np.where((face==1)&(rays[hit,1]>0),.65,1)
                shade *= 1+np.sin(pos[hit]@[1.46,7.51,8.2])*.035
                rgb = cmap[value[hit]]*shade[:,None]
                fog = np.minimum(d/130,.62)
                img[idx[hit]] = np.clip(rgb*(1-fog)+fog*[98,111,137],0,255).astype(np.uint8)
            keep = live & ~hit
            idx,rays,delta,step,pos,dt = (a[keep] for a in (idx,rays,delta,step,pos,dt))
    return Image.fromarray(img.reshape(height,width,3))


CAMERAS = {
    "jiaohuang": ((0,3.5,-19),(0,6.4,-54)),
    "haishen_dian": ((0,3.4,-15),(-1,8,-31)),
    "spawn": ((0,2.6,-39),(-1,1.7,-48)),
    "shenghun": ((-8,1.72,-1),(-13,1.25,-6)),
    "tiandou_palace": ((2,3,-5),(-11,3.5,-26)),
    "qibao": ((0,2.2,-39),(0,2,-53)),
    "haotian": ((14,.7,-62),(14,3.1,-77)),
    "tiandou_college": ((-5,2.4,-46),(-17,1.3,-49)),
}


def audit(save, report, folder):
    metrics = json.loads(report.read_text(encoding="utf8"))
    footer = Image.new("RGB",(984,1224),"#101928")
    counts = []
    seen = set()
    unsupported = {}
    for key in SITES:
        site = Site(key,save,{})
        _,clusters=connected(site)
        for pts in clusters:
            name=site.get(*pts[0])
            pos=site.absolute(*pts[0])
            if name.endswith("_leaves") or pos in seen:
                continue
            seen.add(pos)
            unsupported.setdefault(key,[]).append([name,pts[0],len(pts)])
    for x0 in (3008,3050,3143,3233,3276):
        site=Site("haotian",save,{},origin=(0,"山道",x0,93 if x0!=3276 else 120,-1940))
        _,clusters=connected(site)
        for pts in clusters:
            name=site.get(*pts[0])
            pos=site.absolute(*pts[0])
            if name.endswith("_leaves") or pos in seen:
                continue
            seen.add(pos)
            unsupported.setdefault("mountain_road",[]).append([name,pos[1:],len(pts)])
    n,issues=verify_road(save,{})
    checks={"loose_nonfoliage":unsupported,"road_steps":n,"road_errors":issues}
    (folder/"structure.json").write_text(json.dumps(checks,indent=2),encoding="utf8")
    assert not issues,issues
    for key in SITES:
        item = metrics["sites"][key]
        site = Site(key,save,{})
        site.rooms = item["room_bays"]
        site.goals = item["goals"]
        n,blocked,rooms,guards = routes(site)
        assert n and not blocked and not rooms, (key,blocked,rooms)
        assert n==item["after"], (key,n,item["after"])
        counts.append([key,n,len(site.goals),len(site.rooms),guards])
        if key in CAMERAS:
            index = list(CAMERAS).index(key)
            image = render(site,*CAMERAS[key])
            x,y = 8+(index%2)*488,8+(index//2)*304
            footer.paste(image,(x,y))
            ImageDraw.Draw(footer).text((x,y+277),key.upper().replace("_"," ")+"   /   VOXEL SECTION",fill="#d7e0ec")
        print(key,n,len(site.goals),len(site.rooms),flush=True)
    footer.save(folder/"interiors.png")
    (folder/"walk.json").write_text(json.dumps(counts,indent=2),encoding="utf8")


if __name__=="__main__":
    audit(*map(Path,sys.argv[1:]))
