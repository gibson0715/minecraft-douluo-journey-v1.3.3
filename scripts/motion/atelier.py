"""Build all double-form variants and ensure each boss action has a timed move."""
from champions import PALETTE,humanoid
from leviathans import whale,scorpion,ape,bull
from poses import bake,POSES,BOSS

def models():
    return [whale(),scorpion(),ape(),bull(),bull('garden_guardian')]+[humanoid(key)for key in PALETTE]
def build():
    rigs=models()
    for k,v in BOSS.items():
        assert len(POSES[k])==len(v['moves']),k
    assert len({s[0] for seq in POSES.values()for s in seq})==sum(map(len,POSES.values()))
    total=0
    for r in rigs:
        total+=r.encode()+bake(r)
    print(len(rigs),'boss rigs',sum(map(len,POSES.values())),'moves',total,'bytes')
if __name__=='__main__':build()
