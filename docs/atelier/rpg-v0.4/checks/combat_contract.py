"""Numeric examples for the requirements. Pure Python 3.10+. No game, disk or network."""
from decimal import Decimal as D
import unittest as u


def cut(contact_list):
    """Input is already sorted by time and distance. Shield policy belongs to game integration."""
    accepted = set()
    out = []
    for target, result in contact_list:
        if result == 'wall' or len(accepted) == 5:
            break
        if target in accepted or result in ('evade', 'graze', 'ally'):
            continue
        part = {'normal': D(1), 'armor': D('.4'), 'hard': D('.1'),
                'crack': D('1.3'), 'final': D('1.5')}[result]
        out.append((target, (64, 48, 32, 24, 16)[len(accepted)] * part))
        accepted.add(target)
        if result == 'hard':
            break
    return dict(out)


def front(tick):
    x = min(4, max(0, tick-7))
    return min(20, x*(D('4.875')+D('.125')*x))


def targets(frames):
    previous = D(0)
    contacts = []
    cap = D(20)
    for t in range(8, 12):
        rows, wall = frames.get(t, ([], 20))
        cap = min(cap, D(str(wall)))
        end = min(cap, front(t))
        for z, name, status in sorted(rows):
            if (previous < z or t == 8 and z == 0) and z <= end:
                contacts.append((name, status))
        if end >= cap:
            break
        previous = end
    return cut(contacts)


def stomp(*waves):
    result = []
    for outcome in waves:
        if outcome == 'avoid':
            continue
        assert outcome in ('hit', 'cover')
        result.append(D(18)*(D('.75') if result else 1)*(D('.4') if outcome == 'cover' else 1))
    return result


def rock_round(events):
    struck = {}
    for rock, target, result in events:
        if result not in ('hp', 'poise'):
            continue
        s = struck.setdefault(target, set())
        if len(s) < 2:
            s.add(rock)
    return {k: len(v) for k, v in struck.items()}


def spirit(start, wait, full):
    return min(100, start + (20 if full else 10) + (6 if full else 3)*min(5, max(0, wait//20)))


def jets(actions):
    # None = missed pulse. An attempted but missed strike is a legitimate step.
    sequence = []
    hits = []
    for action in actions:
        if action is None:
            sequence.clear()
            hits.clear()
        else:
            sequence.append('skill' if action == 'skill' else len(sequence)+1)
            hits.append(action != 'miss')
    return sequence, 30 if len(hits) == 3 and all(hits) else 0


def weakness(party, struck):
    return 40 if not struck else 20 if party else 0


def weight(time, total, base, rescues):
    extra = len(set(rescues))*20
    if not extra and (time*2 < total or base < 30):
        return 0
    return 2 if base+extra >= 90 else 1.5 if base+extra >= 60 else 1


def save_credit(before, loss, help_events):
    # Fixture only: events express realised healing/prevention in a single danger.
    # Not a general shield or mixed damage simulation.
    added = sum(q for _,q in help_events)
    if before > loss or before+added <= loss:
        return set()
    necessary = {name for name,q in help_events if before+added-q <= loss}
    if necessary:
        return necessary
    for name,q in help_events:
        before += q
        if before > loss:
            return {name}


def required(renewals, hit):
    # Times in ticks. Half-open expiry for the 60-tick trial.
    def survived(skip):
        expires = 60
        for tick, player in renewals:
            if player == skip or tick >= hit:
                continue
            if tick >= expires:
                return False
            expires = tick+60
        return hit < expires
    if not survived(None):
        return set()
    return {who for _,who in renewals if not survived(who)}


class Examples(u.TestCase):
    def test_R22_rolling(self):
        history = [(0, 18), (20, 24), (39, 17)]
        room = lambda t: max(0, 60-sum(x for s,x in history if t-40 < s <= t))
        self.assertEqual((room(39), room(40)), (1,19))
        self.assertEqual(min(50, room(39)), 1)

    def test_R48_R50(self):
        self.assertEqual([q*(100-65)/100 for q in (20,40)], [7,14])
        self.assertEqual(D('144')*D('.3'), D('43.2'))
        self.assertEqual((5*3, 3*5, 1*15), (15,15,15))

    def test_R56_R60_63(self):
        self.assertEqual(20*D('.4'), 8)
        events = [('a','one','parry'), ('a','two','parry'), ('a','one','hp'),
                  ('a','one','hp'), ('a','two','hp'), ('b','one','hp'), ('c','one','hp')]
        events += [(r, 'boss','poise') for r in 'abac']
        res = rock_round(events)
        self.assertEqual(res, {'one':2,'two':1,'boss':2})
        self.assertEqual(res['one']*8, 16)

    def test_R68_71(self):
        self.assertEqual(stomp('avoid','hit'), [18])
        self.assertEqual(stomp('avoid','avoid'), [])
        self.assertEqual(stomp('hit','hit'), [18,D('13.5')])
        self.assertEqual(sum(stomp('hit','hit')), D('31.5'))
        self.assertEqual(stomp('cover','cover'), [D('7.2'),D('5.4')])

    def test_R76_85(self):
        self.assertEqual([spirit(5,t,True) for t in (0,19,20,40,60,80,99,100,120)],
                         [25,25,31,37,43,49,49,55,55])
        self.assertEqual([spirit(5,t,False) for t in (0,20,100)], [15,18,30])
        self.assertEqual(spirit(91,20,True), 100)
        self.assertEqual([40+20*n for n in range(4)], [40,60,80,100])

    def test_R99_R103(self):
        target = lambda results: 'original' if 'perfect' in results else 'track'
        self.assertEqual(target(['evade','perfect','block']), 'original')
        self.assertEqual(target(['perfect','evade']), 'original')
        self.assertEqual(target(['evade','block']), 'track')
        self.assertEqual(40+40,80)

    def test_R109_114(self):
        self.assertEqual(jets(['hit','skill','hit']), ([1,'skill',3],30))
        self.assertEqual(jets(['hit','miss','hit']), ([1,2,3],0))
        self.assertEqual(jets(['hit',None,'hit']), ([1],0))
        total = sum(jets(['hit']*3)[1] for _ in range(4))
        self.assertEqual(total,120)
        breaks = 0
        active = True
        meter = 0
        for _ in range(4):
            if active:
                meter += 30
                if meter >= 100:
                    meter, breaks, active = 0, breaks+1, False
        self.assertEqual((meter,breaks), (0,1))

    def test_R119_120(self):
        allowed = [t for t in range(94,108) if 100-2 <= t < 100+3]
        self.assertEqual(allowed,[98,99,100,101,102])
        self.assertEqual([0 if t in allowed else 20*.5 for t in (97,98,102,103)],[10,0,0,10])

    def test_R129_131(self):
        self.assertEqual([weakness(p,h) for p in (False,True) for h in (False,True)],[40,0,40,20])
        self.assertEqual(cut([('whale','final')]),{'whale':96})

    def test_R144_151(self):
        self.assertEqual(weight(89,180,100,[]), 0)
        self.assertEqual(weight(70+30+15,180,30,[]), 1)
        self.assertEqual([weight(90,180,s,[]) for s in (29,30,59,60,89,90)], [0,1,1,1.5,1.5,2])
        self.assertEqual(weight(3,180,0,['danger']), 1)
        self.assertEqual(weight(90,180,20,['d','d','d']), 1)
        self.assertEqual(weight(90,180,20,['d','e']), 1.5)
        self.assertEqual(weight(91,180,max(29,91),[]), 2)

    def test_R152_153(self):
        events = [('heal',12), ('shield',12)]
        self.assertEqual(save_credit(10,30,events), {'heal','shield'})
        self.assertEqual(save_credit(20,30,events), {'heal'})
        self.assertEqual(save_credit(20,30,events[::-1]), {'shield'})
        self.assertEqual(save_credit(6,30,events), set())

    def test_R175_178(self):
        deadline = 108+40
        began = 144
        self.assertTrue(began < deadline < 150)
        self.assertEqual(max(0,deadline-136),12)
        self.assertEqual(max(0,deadline-150),0)

    def test_R179_183(self):
        layers = lambda tick: max(0,2-tick//80)
        self.assertEqual([layers(t) for t in (60,79,80,159,160)], [2,2,1,1,0])
        self.assertEqual(layers(60)+1,3)
        self.assertEqual([100*D(v) for v in ('.2','1','1.3')],[20,100,130])

    def test_R187_195(self):
        candidates = [(2,'a'),(4,'b'),(5,'c')]
        near = lambda cool: min((d,key) for d,key in candidates if key not in cool and d <= 4)
        self.assertEqual(near(set()),(2,'a'))
        self.assertEqual(near({'a'}),(4,'b'))
        self.assertEqual(max(60,30),60)
        self.assertEqual(100*D('.02')*5,10)
        self.assertEqual(130+60,190)

    def test_R196_197(self):
        self.assertEqual(required([(40,'A')],50),set())
        self.assertEqual(required([(40,'A'),(80,'B')],120), {'A','B'})
        self.assertEqual(required([(40,'A'),(80,'A')],120), {'A'})
        self.assertEqual(required([(40,'A'),(80,'B')],140),set())

    def test_R198_200(self):
        self.assertEqual([front(i) for i in range(7,12)],[0,5,D('10.25'),D('15.75'),20])
        play = {8: ([(4,'near','normal'),(15,'left','normal')],20),
                10: ([(15,'entered','normal'),(3,'late','normal')],20)}
        self.assertEqual(targets(play),{'near':64,'entered':48})
        play[9] = ([],9)
        self.assertEqual(targets(play),{'near':64})

    def test_R201_205(self):
        base = [(i,'normal') for i in range(1,7)]
        self.assertEqual(cut(base),{1:64,2:48,3:32,4:24,5:16})
        base[1] = (2,'evade')
        self.assertEqual(cut(base),{1:64,3:48,4:32,5:24,6:16})
        self.assertEqual(cut(base[:2]+[(3,'crack')])[3],D('62.4'))
        self.assertEqual(cut([(1,'normal'),(2,'normal'),(3,'crack')])[3],D('41.6'))
        self.assertEqual(cut([(1,'graze'),(1,'crack'),(1,'armor')]),{1:D('83.2')})
        self.assertEqual(cut([(1,'hard'),(2,'crack')]),{1:D('6.4')})
        self.assertEqual(cut([(1,'armor'),(2,'wall'),(3,'normal')]),{1:D('25.6')})


if __name__ == '__main__':
    u.main(verbosity=2)
