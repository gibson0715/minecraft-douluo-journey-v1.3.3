"""Generate a standalone map copy. Python 3.11+, nbtlib, NumPy and SciPy."""
import argparse
import json
from collections import deque, Counter
from studio import *
from halls import HALLS
from districts import outside
from rebuild import refine


def disconnected(s):
    # Six-face graph over all new solids. A component needs at least one original solid anchor.
    fresh = {(x,y,z) for x,y,z in s.log if s.get(x,y,z) not in ("air","light")}
    loose = []
    while fresh:
        pending = [fresh.pop()]
        explored = []
        grounded = False
        while pending:
            u,v,w = pending.pop()
            explored.append((u,v,w))
            for p in ((u+1,v,w),(u-1,v,w),(u,v+1,w),(u,v-1,w),(u,v,w+1),(u,v,w-1)):
                if not (-56<=p[1]<72 and abs(p[0])<=80 and abs(p[2])<=80):
                    continue
                if p in fresh:
                    fresh.remove(p)
                    pending.append(p)
                else:
                    # A previously checked site may support an adjacent one.
                    # Original solids removed by either site must never act as anchors.
                    linked=s.changes.get(s.absolute(*p))
                    if linked and linked[2]==s.key:
                        continue
                    b=s.get(*p)
                    if not walk(b) and b not in ("water","lava","wheat","light"):
                        grounded=True
        if not grounded:
            loose.extend(explored)
    return loose


def routes(s, initial=False):
    # A two-block-high pedestrian can jump one full block and must have head clearance.
    # Treat slabs/stairs as solid for support, exclude fences, ladders and liquids as floors.
    lo,hi = -14,max(10,max((v for u,v,w in s.goals),default=0)+2)
    section = s.volume[15+lo:18+hi]
    def solid(b):
        return not walk(b) and not b.endswith(("_fence","_wall","fence_gate","_pane")) and b not in {
            "air","water","lava","wheat","snow","chain","flower_pot","lantern","soul_lantern","iron_bars"}
    def clear(b):
        return walk(b) or b in {"wheat","snow"}
    support = np.array([solid(k) for k in s.palette])[section]
    air = np.array([clear(k) for k in s.palette])[section]
    if not initial:
        for (x,y,z) in s.log:
            if lo-1<=y<=hi+1:
                p = (y-lo+1,z+80,x+80)
                support[p] = solid(s.get(x,y,z))
                air[p] = clear(s.get(x,y,z))
    valid = support[:-2]&air[1:-1]&air[2:]
    reached = np.zeros_like(valid)
    queue = deque()
    for y in (0,-1,1,-2):
        if valid[y-lo,80,80]:
            queue.append((y-lo,80,80))
            reached[y-lo,80,80] = True
            break
    while queue:
        y,z,x = queue.popleft()
        for w,u in ((z-1,x),(z+1,x),(z,x-1),(z,x+1)):
            if min(w,u)<0 or max(w,u)>160:
                continue
            for v in (y,y+1,y-1):
                if v<0 or v>=valid.shape[0] or reached[v,w,u] or not valid[v,w,u]:
                    continue
                if v>y and not air[y+3,z,x] or v<y and not air[v+3,w,u]:
                    continue
                reached[v,w,u] = True
                queue.append((v,w,u))
    def accessible(x,y,z):
        return bool(reached[y-lo,z+80,x+80])
    return int(reached.sum()), [p for p in s.goals if not accessible(*p)], [
        p for p in s.rooms if not accessible(*p[1:])], [
        (x,y,z) for x,y,z in s.guards if lo<=y<=hi and abs(x)<=80 and abs(z)<=80 and
        not reached[y-lo,z+80,x+80]]


def generate(source, cache=None, sites=None, strict=True):
    changes = {}
    report = {}
    for k in sites or SITES:
        s = Site(k,source,changes,cache)
        if k in HALLS:
            HALLS[k](s)
        outside(s)
        refine(s)
        loose = disconnected(s)
        before,_,oldrooms,oldguards = routes(s,True)
        after,blocked,rooms,guards = routes(s)
        lost = [p for p in rooms if p not in oldrooms]
        lost_guards = [p for p in guards if p not in oldguards]
        print(k,"blocks",len(s.log),"rooms",len(s.rooms)-len(rooms),"/",len(s.rooms),
              "reach",before,after,"goals",blocked,"lost",lost,lost_guards,
              "loose",len(loose),loose[:4],flush=True)
        if strict:
            assert not loose and not lost_guards and not blocked and not rooms and after
        report[k] = dict(edits=len(s.log),goals=s.goals,unreached=blocked,
                         room_bays=s.rooms,unreached_bays=rooms,before=before,after=after,
                         lost_guards=lost_guards,loose=loose,repairs=s.repairs)
    from support import settle
    settle(source,cache,changes,report,routes,strict)
    if "haotian" in report:
        from summit import verify_road
        total,errors=verify_road(source,changes)
        report["haotian"].update(crossing_steps=total,crossing_errors=errors)
        if strict:
            assert not errors
    by_owner=Counter(k for _,_,k in changes.values())
    for k,item in report.items():
        item["edits"]=by_owner[k]
    return changes,report


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pristine",type=Path)
    parser.add_argument("report",type=Path)
    parser.add_argument("--output",type=Path)
    parser.add_argument("--survey-cache",type=Path)
    parser.add_argument("--sites",nargs="+")
    args = parser.parse_args()
    assert __debug__ and not args.report.resolve().is_relative_to(args.pristine.resolve())
    edits,summary = generate(args.pristine,args.survey_cache,args.sites,bool(args.output))
    metrics = dict(sites=summary,blocks=len(edits),materials=Counter(v[1] for v in edits.values()))
    if args.output:
        assert not args.sites
        metrics["regions"] = world_io.write_copy(args.pristine.resolve(),args.output.resolve(),edits)
    args.report.write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding="utf8")
