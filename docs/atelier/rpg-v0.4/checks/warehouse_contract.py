"""Executable contract for the author. Temporary SQLite only. No game, network or save file access."""
from contextlib import contextmanager,closing
from pathlib import Path
from tempfile import TemporaryDirectory
import sqlite3


def connect(path):
    c=sqlite3.connect(path,isolation_level=None,timeout=3)
    c.execute("pragma synchronous=FULL")
    c.execute("pragma foreign_keys=ON")
    c.executescript("""
    create table if not exists item(
      source text primary key, owner text not null, kind text not null, data text not null,
      total integer not null check(total>0),
      stored integer not null default 0 check(stored>=0),
      waiting integer not null default 0 check(waiting>=0),
      following integer not null default 0 check(following in(0,1)),
      consumed integer not null default 0 check(consumed>=0),
      check(total=stored+waiting+following+consumed),
      check(kind!='ring' or total=1),check(kind='ring' or following=0)
    );
    create unique index if not exists lead on item(owner) where following=1;
    create table if not exists release(
      event text primary key, owner text not null, data text not null, room integer not null
    );
    """)
    return c


@contextmanager
def transaction(c):
    c.execute("begin immediate")
    try:
        yield
        c.commit()
    except BaseException:
        c.rollback()
        raise


def deliver(c,source,owner,kind,data,count,room,*,auto_follow=True,fail=False):
    """room denotes units the current inventory simulation can accept, not a client-supplied slot count."""
    assert type(count) is int and count>0 and type(room) is int and room>=0
    with transaction(c):
        existing=c.execute("select owner,kind,data,total from item where source=?",(source,)).fetchone()
        if existing:
            if existing!=(owner,kind,data,count):
                raise ValueError('source already assigned with different metadata')
            return False
        lead=kind=='ring' and auto_follow and not c.execute(
            'select 1 from item where owner=? and following=1',(owner,)).fetchone()
        stored=0 if lead else min(count,room)
        c.execute("insert into item values(?,?,?,?,?,?,?,?,0)",
                  (source,owner,kind,data,count,stored,count-stored-int(lead),int(lead)))
        if fail:raise OSError('simulated failure before commit')
    return True


def free_space(c,event,owner,data,room,*,fail=False):
    assert type(room) is int and room>=0
    with transaction(c):
        prior=c.execute("select owner,data,room from release where event=?",(event,)).fetchone()
        if prior:
            if prior!=(owner,data,room):raise ValueError("conflicting event")
            return 0
        c.execute("insert into release values(?,?,?,?)",(event,owner,data,room))
        moved=0
        for src,available in c.execute("select source,waiting from item where owner=? and data=? and waiting>0 order by rowid",(owner,data)).fetchall():
            delta=min(room-moved,available)
            if not delta:break
            c.execute("update item set stored=stored+?, waiting=waiting-? where source=?",(delta,delta,src))
            moved+=delta
            if fail:raise OSError('simulated failure during partial refill')
    return moved


def stop_lead(c,owner,room):
    with transaction(c):
        n=int(room>0)
        return c.execute("update item set following=0,stored=?,waiting=? where owner=? and following=1",(n,1-n,owner)).rowcount


def absorb(c,owner,source,confirmed,*,fail=False):
    if not confirmed:return False
    with transaction(c):
        updated=c.execute("update item set following=0,consumed=1 where source=? and owner=? and kind='ring' and following=1",(source,owner)).rowcount
        if fail:raise OSError("simulated failure during absorption")
        return bool(updated)


def state(c,src):
    return c.execute('select stored,waiting,following,consumed from item where source=?',(src,)).fetchone()


def expect_fail(exception,fn):
    try:fn()
    except exception:return
    raise AssertionError('expected failure')


def main():
    if not __debug__:raise SystemExit('Run without -O')
    with TemporaryDirectory() as tmp:
        path=Path(tmp)/'only-a-test.sqlite'
        with closing(connect(path)) as c:
            assert deliver(c,'waveA/P1/0','P1','material','crystal',10,0)
            assert state(c,'waveA/P1/0')==(0,10,0,0)
            expect_fail(OSError,lambda:free_space(c,'evt1','P1','crystal',4,fail=True))
            assert state(c,'waveA/P1/0')==(0,10,0,0)
            assert free_space(c,'evt1','P1','crystal',4)==4
            assert state(c,'waveA/P1/0')==(4,6,0,0)
        with closing(connect(path)) as c:
            assert not deliver(c,'waveA/P1/0','P1','material','crystal',10,10)
            assert free_space(c,'evt1','P1','crystal',4)==0
            assert free_space(c,'another-owner','P2','crystal',6)==0
            assert free_space(c,'other-data','P1','crystal-other',6)==0
            assert state(c,'waveA/P1/0')==(4,6,0,0)
            assert free_space(c,'evt2','P1','crystal',6)==6
            assert state(c,'waveA/P1/0')==(10,0,0,0)
            print('PASS 10 -> 4+6 -> reconnect, repeated requests -> 10+0, ownership and metadata checks')
            expect_fail(OSError,lambda:deliver(c,'bone1','P1','bone','left-arm/rare',1,0,fail=True))
            assert not state(c,'bone1')
            assert deliver(c,'bone1','P1','bone','left-arm/rare',1,0)
            expect_fail(ValueError,lambda:deliver(c,'bone1','P1','bone','right-arm/rare',1,0))
            assert state(c,'bone1')==(0,1,0,0)
            print('PASS interrupted initial grant and retry, bone identity preserved')
            for src in ('ringA','ringB'):
                assert deliver(c,src,'P1','ring','year=100000/species=A',1,0)
            assert state(c,'ringA')==(0,0,1,0) and state(c,'ringB')==(0,1,0,0)
            expect_fail(ValueError,lambda:deliver(c,'ringA','P2','ring','year=100000/species=A',1,0))
            assert not absorb(c,'P2','ringA',True)
            assert not absorb(c,'P1','ringB',True)
            assert not absorb(c,'P1','ringA',False)
            expect_fail(OSError,lambda:absorb(c,'P1','ringA',True,fail=True))
            assert state(c,'ringA')==(0,0,1,0)
            assert stop_lead(c,'P1',0)==1 and stop_lead(c,'P1',0)==0
        with closing(connect(path)) as c:
            assert state(c,'ringA')==state(c,'ringB')==(0,1,0,0)
            assert deliver(c,'ringC','P1','ring','year=100000/species=A',1,0)
            assert absorb(c,'P1','ringC',True)
            assert not absorb(c,'P1','ringC',True)
            assert state(c,'ringC')==(0,0,0,1) and state(c,'ringA')==(0,1,0,0)
            assert not deliver(c,'ringC','P1','ring','year=100000/species=A',1,0)
            assert deliver(c,'ringD','P1','ring','year=100000/species=B',1,0)
            assert stop_lead(c,'P1',1)==1 and state(c,'ringD')==(1,0,0,0)
            print('PASS one follower, same-year same-species records, disconnect recovery, rejected duplicate winner, single consumption')
            for i in range(1,21):
                for room in range(0,21):
                    token=f'sweep/{i}/{room}'
                    assert deliver(c,token,token,'material','ore',i,room)
                    assert state(c,token)==(min(room,i),max(0,i-room),0,0)
                    assert not deliver(c,token,token,'material','ore',i,room)
            assert c.execute("pragma integrity_check").fetchone()==('ok',)
            print('PASS 420 independent capacity cases and their repeated grants, SQLite integrity OK')
            print('Scope: reference model only. Minecraft, cross-file commit and real server crash not tested.')


if __name__=='__main__':main()
