"""Rebuild the pedestrian route data after revising Knoxville's street layout."""
import sys,json,heapq,random,math,zlib
from collections import defaultdict
from math import hypot,cos,sin,dist
sys.argv.append('--test')
import Knoxville as g
R=random.Random(457)
points=[];grid=defaultdict(list);edges=defaultdict(dict)
def key(x,y):return int(x//5),int(y//5)
def near(x,y,r):
    X,Y=key(x,y);d=math.ceil(r/5)
    for i in range(X-d,X+d+1):
        for j in range(Y-d,Y+d+1):
            for n in grid.get((i,j),()):
                if hypot(points[n][0]-x,points[n][1]-y)<=r:yield n
def add(p):
    i=len(points);points.append(p);return i
def link(i,j,s=-2):
    if i==j:return
    a=dist(points[i],points[j])
    edges[i][j]=edges[j][i]=(a,s)
def clear(x,y):
    for a,b,u,v,L,w in g.curbs.get(g.prop_key(x,y),()):
        if -.36<(x-a)*u+(y-b)*v<L+.36 and abs((x-a)*v-(y-b)*u)<w+.36:return False
    return not g.blocked(x,y,.31) and not g.on_fence(x,y)
def free(p,q):
    m=math.ceil(dist(p,q)/.48)
    return all(clear(p[0]+(q[0]-p[0])*k/m,p[1]+(q[1]-p[1])*k/m) for k in range(1,m))
def node(p,range_=3.6):
    good=sorted(near(*p,range_),key=lambda i:dist(points[i],p))
    if good and dist(points[good[0]],p)<.28:return good[0]
    idx=add(p)
    for i in good[:5]:
        if free(p,points[i]):link(i,idx)
    grid[key(*p)].append(idx)
    return idx
for a,b,c,d,w,name in g.segments:
    if w not in (4.1,g.LINCOLN_W):continue
    L=hypot(c-a,d-b);u=(c-a)/L;v=(d-b)/L
    if abs(a)>2450 or abs(b)>3100:continue
    for side in [-1,1]:
        t=(w+2.9)*side
        for k in range(math.ceil(L/3)):
            x=a+t*v+u*k*3;y=b-t*u+v*k*3
            if clear(x,y):node((x,y))
print('nodes',len(points),flush=True)
for (x,y),arms in g.network.items():
    if len(arms)<3:continue
    site=g.signal_sites.get((x,y),-1)
    for arm,L in arms.items():
        if L<13:continue
        u=(arm[0]-x)/L;v=(arm[1]-y)/L
        w=g.LINCOLN_W if ((x,y),arm) in g.lincoln_edges else 4.1
        start=(7.4 if abs(v)>abs(u) else 10.4) if site>=0 else 7
        for along in [start,start+1,start+2,start-.8]:
            A=x+u*along;B=y+v*along
            p=(A+v*(w+2.9),B-u*(w+2.9));q=(2*A-p[0],2*B-p[1])
            if not clear(*p) or not clear(*q):continue
            if not all(not g.blocked(A+v*k*.4,B-u*k*.4,.31) and not g.on_fence(A+v*k*.4,B-u*k*.4) for k in range(-int((w+2.9)/.4),int((w+2.9)/.4)+1)):continue
            i=node(p,5);j=node(q,5)
            if edges[i] and edges[j]:link(i,j,site);break
print('crossings',sum(s!=-2 for row in edges.values() for l,s in row.values())//2,flush=True)
def door(x,y,u,v,maxgap):
    for r in (.6,1.,1.7,2.4,3.2,4.2,5.5):
        p=x+r*u,y+r*v
        if not clear(*p):continue
        for j in sorted(near(*p,maxgap),key=lambda j:dist(points[j],p))[:20]:
            if edges[j] and free(p,points[j]):
                i=add(p);link(i,j);return i
houses=[]
for h,(a,r) in g.porches.items():
    x,y=g.homes[h][:2]
    if abs(x)>2350 or abs(y)>3000:continue
    i=door(x+r*cos(a),y+r*sin(a),cos(a),sin(a),23)
    if i:houses.append(i)
shops={}
for (_,_,name),(x,y,t) in g.anchors.items():
    i=door(x,y,sin(t),cos(t),48)
    if i:shops[i]=name
print('doors',len(houses),len(shops),flush=True)
from collections import Counter
trips=[];used=set();counts=Counter()
def search(start,goals,limit,k):
    parent={};cost={start:0};queue=[(0,start)];found=[]
    while queue:
        length,i=heapq.heappop(queue)
        if length>limit:break
        if cost[i]<length:continue
        if i!=start and i in goals and length>38:
            path=[i]
            while path[-1]!=start:path.append(parent[path[-1]])
            found.append(path[::-1])
            if len(found)>=k:break
        for j,(l,s) in edges[i].items():
            c=length+l
            if c<cost.get(j,1e10):
                cost[j]=c;parent[j]=i;heapq.heappush(queue,(c,j))
    return found
def store(path,label):
    global trips
    if (path[0],path[-1]) in used:return
    used.add((path[0],path[-1]))
    rows=[]
    for a,b in zip(path,path[1:]):
        x,y=points[a];s=edges[a][b][1]
        counts[s]+=1
        rows.append([round(x,2),round(y,2),s])
    rows.append([round(t,2) for t in points[path[-1]]]+[-2])
    trips.append([label,rows])
homes=set(houses)
for i,label in shops.items():
    for path in search(i,homes,1050,60)[::2]:store(path[::-1],label)
print('business routes',len(trips),len(set(t[0] for t in trips)),flush=True)
for i in houses:
    candidates=search(i,homes,370,14)
    if not candidates:continue
    for p in R.sample(candidates,min(2,len(candidates))):store(p,'')
for site in range(4):
    for i,row in edges.items():
        for j,(_,s) in row.items():
            if i<j and s==site:
                a=search(i,homes,620,3);b=search(j,homes,620,3)
                for p,q in zip(a,b):
                    if not set(p)&set(q):store(p[::-1]+q,'')
print('routes',len(trips),counts,'near',sum(any(math.hypot(x,y)<95 for x,y,s in r) for _,r in trips),flush=True)
print(sorted(set(t[0] for t in trips)))
rows=trips;trips=[];used=set()
import struct
for i,label in shops.items():
 if label in ('Anytime Fitness','Hy-Vee','Grand Theater','The Coffee Connection'):
  for p in search(i,{j for j in homes if 14<math.hypot(*points[j])<120},1180,17):
   store(p[::-1],label)
rows+=trips
# Keep the tutorial neighborhood's gym trip in the same timetable slot.
cal=next(i for i,(name,path) in enumerate(rows) if name=='Anytime Fitness' and dist(path[0][:2],(-51.59,-14.67))<.25)
rows[6513],rows[cal]=rows[cal],rows[6513]
out=bytearray();meta=[];grid={}
for ix,(label,r) in enumerate(rows):
 length=0;last=None;start=len(out)
 for x,y,s in r:
  if last:length+=dist(last,(x,y))
  out.extend(struct.pack('<fffb',x,y,length,s))
  grid.setdefault('%d,%d'%(x//96,y//96),set()).add(ix)
  last=x,y
 meta.append((label,start,len(r),round(length,2)))
header=json.dumps([meta,{k:sorted(v) for k,v in grid.items()}],separators=(',',':')).encode()
open('sidewalks.dat','wb').write(zlib.compress(struct.pack('<I',len(header))+header+out,8))
print(len(meta),len(trips),[(k,t[1][0]) for k,t in enumerate(rows) if k>=6495 and t[0]=='Anytime Fitness'][:5])
