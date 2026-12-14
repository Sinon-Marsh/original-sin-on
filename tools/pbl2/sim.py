import json,re,itertools
D=json.load(open('/home/claude/original-sin-on/data/pbl.json'))
def parse(a):
    a=re.sub(r'^\s*\[[^\]]*\]\s*','',a).strip()
    seq=[]
    for part in a.split('/'):
        part=part.strip()
        if part:
            x,y=part.split(',');seq.append((int(x),int(y)))
        seq.append('/')
    seq.pop()  # last added slash
    return seq
def cuts(a):return a.count('/')
# labelled units: top pieces 'T0'..; each corner covers 2 units
def layer(prefix):
    u=[]
    for k in range(4):u+=[prefix+'c%d'%k]*2+[prefix+'e%d'%k]
    return u
def rot(l,n):n%=12;return l[-n:]+l[:-n] if n else l[:]
SG=[1,1]
def solved():return (layer('T'),rot(layer('B'),1),0)
def ok(l):return l[11]!=l[0] and l[5]!=l[6]
def apply(st,seq):
    t,b,m=st
    for mv in seq:
        if mv=='/':
            if not(ok(t) and ok(b)):return None
            t,b=t[:6]+b[6:],b[:6]+t[6:];m^=1
        else:
            t=rot(t,SG[0]*mv[0]);b=rot(b,SG[1]*mv[1])
    return (t,b,m)
def inv(seq):return [mv if mv=='/' else (-mv[0],-mv[1]) for mv in reversed(seq)]
def slots(l):
    # cube shape layer -> 8-tuple of piece names in slot order starting at first corner boundary
    # find offset o in 0..2 so that l[o]==l[o+1] corner and pattern CCE
    for o in range(3):
        if all(l[(o+3*k)%12]==l[(o+3*k+1)%12] and 'c' in l[(o+3*k)%12] and 'e' in l[(o+3*k+2)%12] for k in range(4)):
            return [l[(o+3*k)%12] for k in range(4)],[l[(o+3*k+2)%12] for k in range(4)],o
    return None
def lkey(l):
    s=slots(l)
    if s is None:return None
    C,E,o=s
    best=None
    for a in range(4):
        Cr=C[a:]+C[:a];Er=E[a:]+E[:a]
        ci=[int(x[-1]) for x in Cr];ei=[int(x[-1]) for x in Er]
        pre=Cr[0][0]
        for b in range(4):
            k=tuple(((x+b)%4) for x in ci)+tuple(((x+b)%4) for x in ei)
            kk=(tuple(p[0] for p in Cr+Er),k)
            if best is None or kk<best:best=kk
    return best,o
def key(st):
    t,b,m=st
    kt=lkey(t);kb=lkey(b)
    if kt is None or kb is None:return None
    return (kt[0],kb[0],m)
import collections
def case_keys():
    cand={}
    for c in D:
        ks=collections.Counter()
        for a in c['a']+[o['a'] for o in c.get('k',[])]:
            s=apply(solved(),inv(parse(a)));k=key(s) if s else None
            if k:ks[k[:2]]+=1
        cand[c['n']]=ks
    owner=collections.Counter()
    for n,ks in cand.items():
        for k in ks:owner[k]+=1
    KEY={}
    for n,ks in cand.items():
        best=sorted(ks.items(),key=lambda kv:(-kv[1],owner[kv[0]]))
        KEY[n]=best[0][0]
    return KEY,cand
