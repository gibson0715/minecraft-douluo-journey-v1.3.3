"""R155–162 的离线参考。仅访问脚本创建的临时 SQLite 库，不连接游戏。"""
from collections import Counter
from contextlib import closing
from itertools import product
from pathlib import Path
import json, sqlite3, tempfile, unittest

def initial(rid, eligible, now):
    # eligible 是冻结后的 UUID -> 整数签数。离线不删除。
    if not all(e in (2,3,4) for e in eligible.values()):
        raise ValueError('invalid tickets')
    return dict(id=rid,source="sample_whale",age=100000,
                eligible=eligible,deadline=now+15000,
                choice={i:[0,True] for i in eligible},state="OPEN",owner=None,
                turn=0,nominees=[],vote={},archive=[],pool={},ticket=None)

def deal(s, owner):
    assert s['owner'] is None and s['state'] in ('OPEN','ESCROW')
    s.update(owner=owner,state="DONE")

def settle(s, now, ticket):
    if s['state']!='OPEN':return
    pop=s['eligible']
    if not pop:
        s['state']='HOLD_EMPTY' # 策划未定，保留记录，不推断成全员明确让出
        return
    if len(pop)>1 and now<s['deadline']:return
    s['pool']={p:pop[p] for p in sorted(pop) if s['choice'][p][1]}
    if not s['pool']:
        s.update(state='ESCROW',turn=1)
        return
    # 上层仅在本次事务中使用一次随机取样。测试由调用者给出固定签索引。
    draw=0 if len(s['pool'])==1 else ticket
    if type(draw)!=int or not 0<=draw<sum(s['pool'].values()):raise ValueError('draw outside pool')
    s['ticket']=draw
    for p,n in s['pool'].items():
        if draw<n:
            deal(s,p)
            return
        draw-=n
    raise AssertionError('ticket not assigned')

def apply(s, now, act, who='', *, cycle=0, to='', seq=0, want=True, ticket=0):
    # now 和 ticket 仅能由逻辑端提供。who 取自当前连接。
    settle(s,now,ticket)
    if who not in s['eligible']:return
    if act=='choose' and s['state']=='OPEN':
        if type(seq)==int and seq>s['choice'][who][0] and type(want)==bool:
            s['choice'][who]=[seq,want]
        return
    if s['state']!='ESCROW' or s['turn']!=cycle or not to:return
    if act=='nominate':
        if to not in s['nominees']:s['nominees'].append(to)
        return
    # preview 表示提名和二次确认之间的浏览步骤。只有 confirm 会写票。
    if act!='confirm' or to not in s['nominees'] or who in s['vote']:return
    s['vote'][who]=to
    counts=Counter(s['vote'].values())
    if counts[to]*2>len(s['eligible']):
        deal(s,to)
    elif len(s['vote'])==len(s['eligible']):
        if sum(v==max(counts.values()) for v in counts.values())>=2:
            s['archive'].append(s['vote'])
            s.update(turn=cycle+1,vote={})
        else:
            s['state']='HOLD_SPLIT' # 全员投完仍为 2、1、1 等，未定，安全停留

class Store:
    def __init__(self,path):
        self.path=path
        with closing(sqlite3.connect(path)) as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS rings(id TEXT PRIMARY KEY, data TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS grants(id TEXT PRIMARY KEY, player TEXT NOT NULL);
            """)
    def update(self,rid,now,act='read',who='',eligible=None,fail=False,**kwargs):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            row=db.execute("SELECT data FROM rings WHERE id=?",(rid,)).fetchone()
            if row:
                s=json.loads(row[0])
            else:
                if eligible is None or act!='open':raise KeyError(rid)
                s=initial(rid,eligible,now)
            before=s['owner']
            apply(s,now,act,who,**kwargs)
            db.execute("INSERT INTO rings VALUES (?,?) ON CONFLICT(id) DO UPDATE SET data=excluded.data",
                       (rid,json.dumps(s,sort_keys=True)))
            if fail:raise RuntimeError("simulated exit between writes")
            if before is None and s['owner'] is not None:
                db.execute("INSERT INTO grants VALUES (?,?)",(rid,s['owner']))
            return s
    def grants(self):
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute("SELECT * FROM grants ORDER BY id").fetchall()

TEAM={'a':4,'b':3,'c':3,'d':4}
class Verify(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.path=Path(d.name)/'test.db'
        self.db=Store(self.path)
        self.db.update('r',0,'open',eligible=TEAM)
    def reconnect(self):
        self.db=Store(self.path)
    def t(self,ms,*args,**kw):
        return self.db.update('r',ms,*args,**kw)
    def escrow(self):
        for p in TEAM:self.t(100,'choose',p,want=False,seq=1)
        self.assertEqual(self.t(14999)['state'],'OPEN')
        self.assertEqual(self.t(15000)['state'],'ESCROW')
        for p,name in zip('ab','xy'):self.t(15100,'nominate',p,to=name,cycle=1)
    def test_offline(self):
        for p in 'abc':self.t(800,'choose',p,want=False,seq=1)
        self.assertEqual(self.t(14999)['state'],'OPEN')
        self.reconnect()
        s=self.t(15000,'choose','d',want=False,seq=1)
        self.assertEqual(s['owner'],'d')
        self.assertEqual(s['pool'],{'d':4})
        self.assertEqual(self.t(99000,'open',eligible={'u':4})['owner'],'d')
        self.assertEqual(self.db.grants(),[('r','d')])
    def test_revert_and_old_packet(self):
        for p in TEAM:self.t(700,'choose',p,want=False,seq=1)
        self.t(14000,'choose','c',want=True,seq=3)
        self.t(14999,'choose','c',want=False,seq=2)
        self.assertEqual(self.t(15000)['owner'],'c')
    def test_only_or_none(self):
        self.assertEqual(self.db.update('s',22,'open',eligible={'q':2})['owner'],'q')
        self.assertEqual(self.db.update('n',22,'open',eligible={})['state'],'HOLD_EMPTY')
        self.assertEqual(self.db.grants(),[('s','q')])
    def test_all_draws(self):
        for mask in range(1,16):
            pool={p:n for i,(p,n) in enumerate(TEAM.items()) if (mask>>i)&1}
            outcomes=[]
            for ticket in range(sum(pool.values())):
                s=initial('demo',TEAM,4000)
                for p in TEAM:
                    if p not in pool:apply(s,4100,'choose',p,want=False,seq=1)
                apply(s,19000,'settle',ticket=ticket)
                outcomes.append(s['owner'])
            self.assertEqual(Counter(outcomes),pool)
    def test_offline_threshold(self):
        self.escrow()
        for voter in 'ab':
            self.t(16000,'confirm',voter,to='x',cycle=1)
        self.reconnect()
        self.assertEqual(self.t(38000)['vote'],{'a':'x','b':'x'})
        self.assertEqual(self.db.grants(),[])
        self.t(39500,'confirm','outsider',to='x',cycle=1)
        self.assertEqual(self.db.grants(),[])
        self.assertEqual(self.t(41000,'confirm','c',to='x',cycle=1)['owner'],'x')
        self.t(42000,'confirm','d',to='y',cycle=1)
        self.assertEqual(self.db.grants(),[('r','x')])

    def test_lock(self):
        self.escrow()
        self.t(15500,'nominate','outsider',to='z',cycle=1)
        self.t(15501,'confirm','a',to='z',cycle=1)
        self.assertEqual(self.t(15600,'preview','a',to='x',cycle=1)['vote'],{})
        self.t(15800,'confirm','a',to='y',cycle=1)
        for name in ('y','x'):
            self.t(15850,'confirm','a',to=name,cycle=1)
        self.assertEqual(self.t(15900)['vote'],{'a':'y'})
        for p,name in zip('bcd','yxx'):result=self.t(17000,'confirm',p,to=name,cycle=1)
        self.assertEqual((result['turn'],result['vote'],result['state']),(2,{},'ESCROW'))
        self.reconnect()
        self.assertEqual(self.t(19000,'confirm','d',to='x',cycle=1)['vote'],{})
        for p in 'abc':s=self.t(19500,'confirm',p,to='x',cycle=2)
        self.assertEqual((s['id'],s['source'],s['age'],s['owner']),('r','sample_whale',100000,'x'))
        self.assertEqual(self.db.grants(),[('r','x')])
    def test_crash_and_retry(self):
        self.escrow()
        for p in 'ab':self.t(16000,'confirm',p,to='y',cycle=1)
        with self.assertRaises(RuntimeError):self.t(17000,'confirm','c',to='y',cycle=1,fail=True)
        self.reconnect()
        self.assertEqual(self.db.grants(),[])
        self.assertEqual(len(self.t(17500)['vote']),2)
        for _ in range(3):self.t(18000,'confirm','c',to='y',cycle=1)
        self.assertEqual(self.db.grants(),[('r','y')])
    def test_split(self):
        self.escrow()
        self.t(15200,'nominate','d',to='z',cycle=1)
        for p,to in zip(TEAM,'xxyz'):s=self.t(16000,'confirm',p,to=to,cycle=1)
        self.assertEqual((s['state'],s['owner'],self.db.grants()),('HOLD_SPLIT',None,[]))
    def test_vote_patterns(self):
        # 每种分布按全部投完时的独立算式判断，提前过半不影响赢家。
        for n in (2,3,4):
            players=list(TEAM)[:n]
            for row in product('xyzw',repeat=n):
                s=initial('test',{p:TEAM[p] for p in players},0)
                for p in players:apply(s,1,'choose',p,want=False,seq=1)
                for name in set(row):apply(s,15000,'nominate','a',to=name,cycle=1)
                for p,name in zip(players,row):apply(s,15010,'confirm',p,to=name,cycle=1)
                target=next((k for k in row if row.count(k)>=n//2+1),None)
                self.assertEqual(target,s['owner'])
                if not target:
                    ranks=sorted([row.count(k) for k in set(row)],reverse=True)
                    self.assertEqual(s['state'],'ESCROW' if ranks[0]==ranks[1] else 'HOLD_SPLIT')
    def test_conflicting_writes(self):
        from concurrent.futures import ThreadPoolExecutor
        self.escrow()
        for p in 'ab':self.t(16000,'confirm',p,to='x',cycle=1)
        requests=[('c','x'),('c','y'),('d','x')]*3
        with ThreadPoolExecutor(max_workers=3) as pool:
            list(pool.map(lambda pair:self.t(16100,'confirm',pair[0],to=pair[1],cycle=1),requests))
        self.assertEqual(self.db.grants(),[('r','x')])
        self.assertEqual(self.t(18000)['owner'],'x')
if __name__=='__main__':
    unittest.main(verbosity=2)
