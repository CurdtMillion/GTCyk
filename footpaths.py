"""Clock-based travel. Detailed simulation starts when the cat is nearby."""
from pathlib import Path
from math import hypot
from struct import Struct,unpack_from
from functools import lru_cache
import json,zlib
from random import Random

POINT=Struct('<fffb') # x, y, metres along path, next crossing (-2 sidewalk, -1 unsignalled)
NAMES=('Jo','Wes','Nell','Cal','June','Ray','Bea','Eli','Max','Lou')
class Timetable:
    def __init__(self):
        raw=zlib.decompress(Path(__file__).with_name('sidewalks.dat').read_bytes())
        start=4+unpack_from('<I',raw)[0]
        self.trips,self.grid=json.loads(raw[4:start])
        self.data=memoryview(raw)[start:]
    def point(self,i,k):
        return POINT.unpack_from(self.data,self.trips[i][1]+k*POINT.size)
    @lru_cache(maxsize=4096)
    def plan(self,i):
        label,_,_,length=self.trips[i]
        rng=Random(457000+i)
        speed=rng.uniform(1.23,1.63)
        duration=length/(2*speed)
        if label=='Grand Theater':leave=rng.randrange(930,1160);stay=112
        elif label in ('KNX.F1T','Anytime Fitness'):leave=rng.choice([375,960])+rng.randrange(90);stay=65
        elif label in ('DQ Grill & Chill',"McDonald's","Deng's Garden",'Hardee\'s','Rib Shack'):
            leave=rng.choice([650,980])+rng.randrange(75);stay=40
        elif label and i%3==0:leave=rng.randrange(360,510);stay=max(45,1010-leave-duration)
        elif label:leave=rng.randrange(475,1035);stay=rng.randrange(20,58)
        else:leave=rng.randrange(360,1210);stay=rng.randrange(20,100)
        if i%43==0 and not label:leave=rng.randrange(0,320)
        if i==6513:leave=483;stay=65
        if i==6515:leave=502;stay=52
        if i==6516:leave=459;stay=48
        if label=='Grand Theater' and duration>180:
            leave=rng.randint(585,805)
        leave=min(leave,1410-rng.randrange(0,90)-2*duration-stay)
        return speed,leave,leave+duration+stay,duration
    def candidates(self,x,y):
        cx,cy=int(x//96),int(y//96)
        return sorted({i for u in range(cx-2,cx+3) for v in range(cy-2,cy+3)
                       for i in self.grid.get(f'{u},{v}',())})
    def locate(self,i,minutes):
        speed,out,back,dur=self.plan(i)
        if out<=minutes<out+dur:sign=1;t=minutes-out
        elif back<=minutes<back+dur:sign=-1;t=dur-(minutes-back)
        else:return
        s=t*speed*2
        lo,hi=0,self.trips[i][2]-1
        while hi-lo>1:
            mid=(lo+hi)//2
            if self.point(i,mid)[2]<=s:lo=mid
            else:hi=mid
        a,b,d,site=self.point(i,lo);c,e,end,_=self.point(i,hi)
        f=(s-d)/max(.001,end-d)
        if site!=-2:f=0 if sign==1 else 1
        return a+f*(c-a),b+f*(e-b),lo if sign==1 else hi,sign

def can_cross(p,x,y,site):
    life=p.life;traffic=life.a.traffic
    dx=x-p.x;dy=y-p.y;length=hypot(dx,dy)
    if site>=0:
        axis=abs(dy)>abs(dx)
        for ahead in (0,min(7.,length/2.4)):
            if life.g['aspect'](site,axis,traffic.signals.time+ahead)!=2:return False
    # Wait for vehicles already occupying the crossing or too close to brake.
    for c in traffic.cars:
        if hypot(c.x-p.x,c.y-p.y)>length+34:continue
        u,v=life.g['cos'](c.t),life.g['sin'](c.t)
        t=max(0,min(1,((c.x-p.x)*dx+(c.y-p.y)*dy)/max(.01,length*length)))
        a=p.x+t*dx-c.x;b=p.y+t*dy-c.y
        if hypot(a,b)<3 or (abs(a*v-b*u)<2.1 and 0<a*u+b*v<4+c.speed*.7+c.speed**2/10):
            return False
    return True

def start(p,i,loc):
    p.route=i+1
    p.x,p.y,p.index,p.sign=loc
    p.name=NAMES[i%len(NAMES)]
    p.speed=p.life.table.plan(i)[0]
    p.cross=False;p.attention=p.pause=0;p.last=''
    p.tick(0)

def advance(p,dt):
    life=p.life;a=life.a;table=life.table;i=p.route-1
    d=hypot(p.x-a.x,p.y-a.y)
    if d>129:
        p.node.hide();p.route=None;return
    k=p.index+p.sign
    if not 0<=k<table.trips[i][2]:
        p.node.hide();p.route=None
        life.finished.add((i,p.sign))
        if p.sign==1:
            _,out,back,duration=table.plan(i)
            life.return_after[i]=a.minutes+max(8,back-out-duration)
        return
    x,y=table.point(i,k)[:2];site=table.point(i,min(k,p.index))[3]
    dx,dy=x-p.x,y-p.y;length=hypot(dx,dy)
    if not p.cross and a.call_time>.55 and d<5 and a.alt<2:p.attention=max(p.attention,1.6)
    p.attention=max(0,p.attention-dt)
    move=p.cross or (not p.attention and (d>.93 or a.alt>1.7))
    p.pass_side=0
    if move and not p.cross:
        # Yield to the person ahead. Break head-on ties by journey ID.
        for q in life.people:
            if q is p or not q.route:continue
            u,v=q.x-p.x,q.y-p.y
            if u*u+v*v<3.24 and u*dx+v*dy>0:
                if q.attention or q.cross:
                    if u*u+v*v<1.:move=False;break
                elif dx*q.ux+dy*q.uy<0:
                    p.pass_side=.26
                elif u*u+v*v<.85:move=False;break
        if move and site!=-2:
            move=can_cross(p,x,y,site)
            if move:p.cross=True
    if move:
        step=min(length,dt*(max(1.98,p.speed) if p.cross else p.speed))
        f=step/max(length,.000001);p.x+=dx*f;p.y+=dy*f;p.phase+=step*4.7
        if step>=length:p.index=k;p.x=x;p.y=y;p.cross=False
    if length>.00001:p.ux,p.uy=dx/length,dy/length
    return dx,dy,move,d
