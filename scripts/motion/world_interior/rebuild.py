"""Detail passes share the survey, carry forward the prior interiors, and own separate footprints."""
import pontiff
import isle
import pastoral
import pagoda
import summit
import imperial
import heraldry
import underworld
import silkroad
import quarter
import capital
import coast
import wilds
import townscape


def refine(s):
    if s.key in ("jiaohuang","wuhun_city"):
        pontiff.rebuild(s)
    if s.key in ("haima","haishen_dian"):
        isle.build(s)
    if s.key=="xingluo_palace":
        imperial.feline(s)
    if s.key=="tiandou_college":
        imperial.college(s)
    if s.key=="tiandou_palace":
        imperial.palace(s)
    if s.key=="landian":
        heraldry.dragon(s)
    if s.key=="xiangjia":
        heraldry.mammoth(s)
    if s.key in underworld.UNDER:
        underworld.UNDER[s.key](s)
    if s.key=="yuexuan":
        silkroad.moon(s)
    if s.key=="suotuo":
        silkroad.rose(s)
    if s.key in capital.BUILD:
        capital.BUILD[s.key](s)
    if s.key=="haiji":
        coast.port(s)
    if s.key=="zizhen":
        coast.pearl(s)
    if s.key in wilds.WILD:
        wilds.WILD[s.key](s)
    if s.key=="jialing":
        townscape.passwall(s)
    if s.key=="spawn":
        pastoral.campus(s)
    if s.key=="shenghun":
        pastoral.hamlet(s)
    if s.key=="qibao":
        pagoda.build(s)
    if s.key=="haoshan":
        summit.trailhead(s)
        s.goal(28,-26)
    if s.key=="haotian":
        summit.build(s)
    if s.key=="gengxin":
        townscape.tower(s)
    quarter.decorate(s)
    if s.key in townscape.DISTRICT:
        townscape.streets(s)
    # Keep only actual changes. Filter no-op strokes after overlapping carved apertures.
    kept=[]
    for p in s.log:
        pt=s.absolute(*p)
        old,new,owner=s.changes[pt]
        if old==new:
            del s.changes[pt]
        else:
            kept.append(p)
    s.log=kept
