"""Repair unsupported original ornaments after all overlapping regional passes."""
from collections import defaultdict,Counter
from form import *

FREE=SOFT|{"light","water","lava","snow","wheat","dandelion","poppy","red_tulip","white_tulip","fern","tall_grass",
           "sunflower","rose_bush","lily_of_the_valley","cornflower","lily_pad","seagrass","tall_seagrass"}
BANNERS={"red_banner","blue_banner"}
ICE={"blue_ice","packed_ice","snow_block"}
AXES=((0,1,0),(0,-1,0),(-1,0,0),(1,0,0),(0,0,-1),(0,0,1))


def frame(s,points):
    dim,_,cx,cy,cz=s.origin
    for ix in range((cx-80)//16,(cx+80)//16+1):
        for iz in range((cz-80)//16,(cz+80)//16+1):
            for x,y,z in points.get((dim,ix,iz),()):
                a,b,c=x-cx,y-cy,z-cz
                if abs(a)<=80 and abs(c)<=80 and -16<=b<=71:
                    yield a,b,c


def connected(s):
    solid=np.array([b not in FREE for b in s.palette])[s.volume]
    for x,y,z in s.log:
        if y>=-16:
            solid[y+16,z+80,x+80]=s.get(x,y,z) not in FREE
    labels,n=nd.label(solid)
    unconnected=[]
    for i,(ys,zs,xs) in enumerate(nd.find_objects(labels),1):
        # Components continuing outside the measured tile cannot be declared floating here.
        if ys.start==0 or xs.start==0 or zs.start==0 or xs.stop==161 or zs.stop==161 or ys.stop==88:
            continue
        yy,zz,xx=np.nonzero(labels[ys,zs,xs]==i)
        pts=[(int(x)+xs.start-80,int(y)+ys.start-16,int(z)+zs.start-80)for y,z,x in zip(yy,zz,xx)]
        unconnected.append(pts)
        solid[ys,zs,xs][labels[ys,zs,xs]==i]=False
    return solid,unconnected


def contact(s,anchor,pts,material):
    best=100
    result=None
    light=material in ("lantern","soul_lantern","wall_torch","torch")
    for x,y,z in pts:
        if s.get(x,y,z) in ("wall_torch","torch","lantern") and not light:
            continue
        for dx,dy,dz in AXES:
            if light and dy==0:
                continue
            if not dy and y<3 and not material in {"dark_oak_stairs","dark_oak_fence"}:
                continue
            path=[]
            for j in range(1,19):
                i=x+j*dx
                h=y+j*dy
                k=z+j*dz
                if abs(i)>80 or abs(k)>80 or h< -16 or h>71:
                    break
                score=j+(3 if light and dy<0 else 0)+(1 if dy==1 and not light else 0)
                if score>=best:
                    break
                if anchor[h+16,k+80,i+80]:
                    if path and s.get(i,h,k) not in ("lantern","chain","wall_torch","torch"):
                        best=score
                        result=path,(dx,dy,dz)
                    break
                if s.get(i,h,k)!="air" or (i,h,k) in s.keep or s.absolute(i,h,k) in s.changes:
                    break
                # No new pillars down into pedestrian circulation, including arena floors.
                if h<=2 and dy<=0 and material not in {"dark_oak_stairs","dark_oak_fence","snow_block","campfire","polished_blackstone","shroomlight"}:
                    break
                if h<=2 and dy<=0 and j>3:
                    break
                path.append((i,h,k))
    if result:
        return result
    # A short elbow joins diagonally drawn chains, light fixtures and glass finials.
    # Search above circulation height only; keep every protected voxel and other landmark intact.
    queue=[(p,[],None) for p in pts if p[1]>=3]
    seen=set(pts)
    for (x,y,z),route,first in queue:
        if len(route)>=6:
            break
        for axis in AXES:
            dx,dy,dz=axis
            if not first and light and dy!=1:
                continue
            pt=i,h,k=x+dx,y+dy,z+dz
            if pt in seen or abs(i)>80 or abs(k)>80 or h<3 or h>71:
                continue
            if anchor[h+16,k+80,i+80]:
                if route and s.get(i,h,k) not in ("lantern","chain","wall_torch","torch"):
                    return route,first
                continue
            if s.get(*pt)=="air" and pt not in s.keep and s.absolute(*pt) not in s.changes:
                seen.add(pt)
                queue.append((pt,[*route,pt],first or axis))
    return None


def brace(s):
    anchor,sets=connected(s)
    attached=[]
    still=[]
    isolated=[]
    for pts in sets:
        if all(s.get(*p) in ("lantern","wall_torch","torch") for p in pts):
            isolated.extend([p] for p in pts)
        else:
            isolated.append(pts)
    for pts in isolated:
        materials=Counter(s.get(*p) for p in pts)
        name=materials.most_common(1)[0][0]
        if name.endswith("_leaves"):
            # The old field generator put single crop cells directly through the bottom
            # of orchard trees. Keep the surrounding harvest and irrigation intact.
            logs=[p for p in pts if s.get(*p).endswith("_log")]
            for x,y,z in logs:
                p=(x,y-1,z)
                if s.get(*p) not in ("wheat","water") or s.get(x,y-2,z) not in ("dirt","farmland"):
                    continue
                if p in s.keep or (x,y-2,z) in s.keep:
                    continue
                if s.get(*p)=="water":
                    block=fence("oak").replace("waterlogged=false","waterlogged=true")
                else:
                    block=s.get(x,y,z)+"[axis=y]"
                    s.put(x,y-2,z,"rooted_dirt",{"farmland"})
                if s.put(*p,block,{"wheat","water"}):
                    attached.append(((x,y,z),p,"orchard"))
                    for u,v,w in pts:
                        anchor[v+16,w+80,u+80]=True
                    break
            continue
        hit=contact(s,anchor,pts,name)
        if not hit:
            still.append((pts[0],len(pts),name))
            continue
        path,(dx,dy,dz)=hit
        if name in ("lantern","soul_lantern","wall_torch","torch") and len(pts)==1:
            block=CHAIN if dy>0 else LOG
            if name in ("lantern","wall_torch","torch"):
                s.put(*pts[0],HANG if dy>0 else LAMP,{name})
        elif name=="chain":
            block=CHAIN if dy else "chain[axis="+("x" if dx else "z")+",waterlogged=false]"
        elif name in ICE:
            block="packed_ice"
        elif name in ("gold_block","iron_block","sea_lantern"):
            block=D if s.key in ("qibao","haishen_dian","jiaohuang","wuhun_city") else B if name=="iron_block" else M
        elif name in ("light_blue_stained_glass","quartz_stairs"):
            block=M
        elif name in ("yellow_terracotta","dark_oak_fence"):
            block=R
        elif s.origin[0]==1 or s.key=="shalu_town":
            block=CHAIN if dy==1 else B
        else:
            block=STONE if dy<0 else LOG
        for index,(x,y,z) in enumerate(path):
            if block==CHAIN and index>0 and path[index-1][1]==y:
                block=BLACK if s.origin[0] else LOG
            assert s.put(x,y,z,block)
            anchor[y+16,z+80,x+80]=True
        for x,y,z in pts:
            anchor[y+16,z+80,x+80]=True
        attached.append((pts[0],path[-1],name))
    return attached,still


def settle(root,cache,changes,report,routes,strict):
    bins=defaultdict(list)
    for dim,x,y,z in changes:
        bins[dim,x//16,z//16].append((x,y,z))
    for key,item in report.items():
        s=Site(key,root,changes,cache)
        s.goals=item["goals"]
        s.rooms=item["room_bays"]
        s.log=list(frame(s,bins))
        start=len(s.log)
        attached,still=brace(s)
        for _ in range(4):
            if not still:
                break
            extra,still=brace(s)
            attached.extend(extra)
            if not extra:
                break
        item["braced"]=attached
        item["unattached"]=still
        for a,b,c in s.log[start:]:
            dim,x,y,z=s.absolute(a,b,c)
            bins[dim,x//16,z//16].append((x,y,z))
        item["edits"]+=len(s.log)-start
        if attached or still:
            print(key,"supports",len(attached),"unattached",len(still),still[:2],flush=True)
    for key,item in report.items():
        s=Site(key,root,changes,cache)
        s.goals=item["goals"]
        s.rooms=item["room_bays"]
        s.log=list(frame(s,bins))
        fixtures=attachments(s)
        item["unsupported_fixtures"]=fixtures
        if fixtures:
            print(key,"fixtures",len(fixtures),fixtures[:3])
            if strict:
                raise AssertionError((key,fixtures))
        _,_,_,initial=routes(s,True)
        reached,blocked,rooms,guards=routes(s)
        lost=[p for p in guards if p not in initial]
        item.update(after=reached,lost_guards=lost,unreached=blocked,unreached_bays=rooms)
        if blocked or rooms or lost:
            print(key,"joint survey",blocked,rooms,lost)
        if strict:
            assert reached and not blocked and not rooms and not lost,(key,blocked,rooms,lost)


def attachments(s):
    missing=[]
    for x,y,z in s.log:
        _,spec,owner=s.changes[s.absolute(x,y,z)]
        if owner!=s.key:
            continue
        if "_wall_sign[" in spec:
            face=spec.split("facing=")[1].split(",")[0]
            dx,dz={"north":(0,1),"south":(0,-1),"east":(-1,0),"west":(1,0)}[face]
            if s.get(x+dx,y,z+dz) in FREE:
                missing.append((x,y,z,spec))
        if spec in (LAMP,SOUL,HANG,ANVIL):
            v=y+1 if spec in (SOUL,HANG) else y-1
            if s.get(x,v,z) in FREE:
                missing.append((x,y,z,spec))
    return missing
