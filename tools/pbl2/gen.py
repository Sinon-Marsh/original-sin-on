import json,collections,time
from sim import *
P=json.load(open('/home/claude/original-sin-on-data/progress.json'))['u']['PBL']
KEY,cand=case_keys()
N=collections.defaultdict(list)
for n,k in KEY.items():N[k].append(n)
SK=key(solved())[:2]
def norm(x):
    x%=12
    return x-12 if x>6 else x
def fmt(seq):
    out=[];cur=[]
    for mv in seq:
        if mv=='/':out.append('/')
        else:out.append('%d,%d'%(norm(mv[0]),norm(mv[1])))
    return ' / '.join(x for x in out if x!='/') if False else ' '.join(out).replace(' / ',' / ')
def tostr(seq):
    parts=[];buf=None
    s=[]
    for mv in seq:
        if mv=='/':s.append('/')
        else:s.append('%d,%d'%(norm(mv[0]),norm(mv[1])))
    return ' '.join(s).replace(' / ',' / ')
def compact(seq):
    # merge consecutive rotations, drop 0,0 at ends
    out=[]
    for mv in seq:
        if mv!='/' and out and out[-1]!='/':
            a=out.pop();mv=(a[0]+mv[0],a[1]+mv[1])
        out.append(mv)
    out=[ (norm(m[0]),norm(m[1])) if m!='/' else m for m in out]
    return out
def s2(seq):
    return ' / '.join('%d,%d'%m if m!='/' else '' for m in seq).replace(' /  / ',' / ').replace('/  /','/ /')
def render(seq):
    # seq of moves and slashes -> "a,b / c,d / ..." with empty rotations shown as nothing ("/ /") unusual; insert 0,0
    toks=[];prev='/'
    for i,m in enumerate(seq):
        if m=='/':
            if prev=='/' and toks:toks.append('0,0')
            toks.append('/')
        else:toks.append('%d,%d'%m)
        prev=m if m=='/' else 'r'
    s=' '.join(toks)
    if s.startswith('/'):s=s
    return s.replace(' / ',' / ')
def state_of(n):
    c=BY[n]
    for a in c['a']+[o['a'] for o in c.get('k',[])]:
        st=apply(solved(),inv(parse(a)))
        if st and key(st)[:2]==KEY[n]:return st
BY={c['n']:c for c in D}
# library
LIB={}
for c in D:
    if c['mc']>5:continue
    u=P.get(str(c['id']),{})
    opts=[]
    if u.get('ai')==-1 and u.get('ca'):opts.append((u['ca'],1))
    for a in [o['a'] for o in c.get('k',[])]+c['a']:opts.append((a,0))
    good=[]
    for a,mine in opts:
        sq=parse(a)
        if cuts(a)>5:continue
        st=apply(solved(),inv(sq))
        if st and key(st)[:2]==KEY[c['n']]:good.append((cuts(a),-mine,a,sq,mine))
    good.sort(key=lambda g:(g[1],g[0]))
    if good:LIB[c['n']]=good[0]
    else:print('no valid lib alg',c['n'])
print('lib',len(LIB),'mine',sum(v[4] for v in LIB.values()))
S0=solved()
def exact(st):return st[0]==S0[0] and st[1]==S0[1]
def finish(st):
    for a in range(12):
        for b in range(12):
            if rot(st[0],a)==S0[0] and rot(st[1],b)==S0[1]:return (a,b)
def routes(n):
    st=state_of(n);R={}
    for X,(cx,_,ax,sqx,mx) in LIB.items():
        for u in range(4):
            for d in range(4):
                seq1=[(3*u,3*d)]+sqx;st1=apply(st,seq1)
                if not st1:continue
                k=key(st1)
                if not k:continue
                k=k[:2]
                if k==SK:continue
                Ys=[y for y in N.get(k,[]) if y in LIB]
                if not Ys:continue
                Y=Ys[0];cy,_,ay,sqy,my=LIB[Y]
                if (X,Y) in R and R[(X,Y)][4]<=cx+cy:continue
                done=False
                for u2 in range(4):
                    for d2 in range(4):
                        seq2=[(3*u2,3*d2)]+sqy;st2=apply(st1,seq2)
                        if st2 and key(st2)[:2]==SK:
                            f=finish(st2)
                            if f is None:continue
                            seq2=seq2+[f]
                            a1=render(compact(seq1));a2=render(compact(seq2))
                            chk=apply(apply(st,parse(a1)),parse(a2))
                            assert chk and exact(chk),(n,a1,a2)
                            R[(X,Y)]=[a1,X,Y,a2,cx+cy,mx+my];done=True;break
                    if done:break
    out=sorted(R.values(),key=lambda r:(r[4],-r[5],r[1],r[2]))
    return out
if __name__=='__main__':
    t=time.time();r=routes('-|Ar');print(time.time()-t,len(r))
    for x in r[:5]:print(x)
