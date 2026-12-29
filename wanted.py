"""Paw alerts. Times are real gameplay seconds. Missions can call report()."""
from math import sin,cos,hypot,atan2,degrees,ceil,pi
from pathlib import Path
from heapq import heappop, heappush
from direct.gui.OnscreenText import OnscreenText
from direct.gui.DirectFrame import DirectFrame
from panda3d.core import Filename

# number of humans, Fetch, seconds out of sight to shed one paw
TIERS=((0,False,0),(0,False,8),(1,False,7),(2,False,8),(2,True,9),(3,True,10))
class Alert:
    def __init__(self):
        self.level=0;self.hidden=self.chase=self.grab=0.
        self.reason='';self.flash=0.
    def report(self,reason,amount=1,cap=5):
        if self.level>=cap:return
        self.level=min(5,cap,self.level+amount)
        self.reason=reason;self.flash=2.6;self.hidden=self.chase=0.
    def step(self,dt,seen,close):
        self.flash=max(0,self.flash-dt)
        if not self.level:return False
        self.grab=self.grab+dt if close else 0.
        if self.grab>=1.15:return True
        if seen and self.level>=2:
            self.hidden=0.;self.chase+=dt
            if self.chase>=18 and self.level<5:self.report('Still in sight')
        else:
            self.chase=0.;self.hidden+=dt
            if self.hidden>=TIERS[self.level][2]:
                self.hidden=0.;self.level-=1
        return False

def build(g,root,draw):
    old=g.get('mesh')
    try:
        mesh=g['Mesh']();g['mesh']=mesh;draw(mesh)
        node=mesh.finish();node.reparentTo(root)
        return node
    finally:g['mesh']=old

def paw(mesh):
    for x,z,r in [(0,-.011,.022),(-.029,.005,.009),(-.011,.023,.010),(.011,.023,.010),(.029,.005,.009)]:
        mesh.face('ffffff',*((x+cos(i*pi/8)*r,0,z+sin(i*pi/8)*r*.95) for i in range(16)))

class Unit:
    def __init__(self,game,dog,number):
        from claws import Guard
        self.guard=Guard(dog)
        self.game=game;self.dog=dog;self.number=number
        g=game.g;box=g['box']
        self.node=game.root.attachNewNode('Officer Fetch' if dog else 'Animal Control')
        self.phase=0;self.legs=[];self.path=[];self.timer=0
        navy='213552';gold='ffbc35';tan='bc783d';dark='422e30';cream='ffe5bb'
        if not dog:
            from neighborhood import Walker
            actor=Walker(game,number*3)
            actor.node.reparentTo(self.node);self.legs=actor.limbs
            def uniform(m):
                box(0,0,.94,.445,.45,.46,navy)
                box(0,0,1.03,.452,.46,.055,'f7df66')
                box(0,-.23,1.265,.087,.03,.095,gold)
                box(0,0,1.67,.32,.32,.118,navy)
                box(0,-.18,1.67,.32,.215,.033,navy)
                box(0,-.166,1.694,.063,.022,.065,gold)
            build(g,actor.node,uniform)
            return
        def body(m):
            def oval(x,y,z,r,h,c):
                g['round_shape'](x,y,[(z+h*sin(j*pi/8),r*cos(j*pi/8)) for j in range(-4,5)],c,12)
            for j in (-.22,0,.22):oval(0,j,.48,.2,.235,tan)
            box(0,0,.47,.42,.51,.21,navy)
            box(0,0,.54,.428,.13,.13,gold)
            oval(0,-.29,.64,.205,.085,navy)
            oval(0,-.32,.82,.223,.23,tan)
            oval(0,-.53,.763,.126,.084,cream)
            oval(0,-.63,.793,.068,.047,'292736')
            for k in (-1,1):
                oval(k*.088,-.516,.875,.034,.041,'201d25')
                oval(k*.092,-.546,.884,.01,.012,'ffffff')
                oval(k*.215,-.305,.795,.079,.177,dark)
            oval(0,-.31,1.01,.21,.108,navy)
            box(0,-.49,.991,.34,.23,.035,navy)
            box(0,-.525,1.034,.065,.025,.07,gold)
            oval(0,-.496,.579,.051,.058,gold)
            for j in range(6):oval(0,.37+.049*j,.5+.047*j,.053,.068,tan if j<4 else dark)
        build(g,self.node,body)
        for side in (-1,1):
            for end in (-1,1):
                def limb(m):
                    box(0,0,-.335,.105,.118,.35,tan)
                    box(0,-.04,-.40,.125,.178,.09,cream)
                part=build(g,self.node,limb);part.setPos(.125*side,.235*end,.403)
                self.legs.append((side*end,part,None))
    def draw(self,dx,dy,delta):
        g=self.game.g
        self.phase+=delta*(7 if self.dog else 4.9)
        self.node.setPos(self.x,-self.y,max(g['foot_level'](self.x,self.y),g['asphalt'](self.x,self.y)))
        self.node.setH(-degrees(atan2(dx,-dy)))
        wave=sin(self.phase) if delta else 0
        for side,leg,arm in self.legs:
            leg.setP(26*side*wave)
            if arm:arm.setP(-22*side*wave)

class Pursuit:
    def __init__(self,a,g):
        self.a=a;self.g=g;self.rng=a.street_life.rng;self.root=a.render.attachNewNode('Animal control')
        self.panel=DirectFrame(parent=a.a2dTopCenter,frameSize=(-.39,.39,-.202,-.019),frameColor=(.035,.061,.089,.92))
        self.panel.setX(.32)
        self.panel.setBin('fixed',65)
        self.icons=[]
        for i in range(5):
            p=build(g,self.panel,paw);p.setPos((i-2)*.108,0,-.079);p.setBin('fixed',66)
            p.setDepthTest(False);p.setDepthWrite(False);self.icons.append(p)
        self.label=OnscreenText(parent=self.panel,pos=(0,-.171),scale=.037,fg=(1,.96,.85,1),mayChange=True)
        self.label.setBin('fixed',67)
        path=Path(__file__).parent/'assets/audio/animals/dog/bark.wav'
        self.bark=a.loader.loadSfx(Filename.fromOsSpecific(str(path.resolve()))) if path.exists() else None
        self.units=[];self.started=False;self.anchor=None;self.reset()
    def reset(self):
        for u in self.units:u.node.removeNode()
        self.units.clear();self.started=False;self.anchor=None
        self.panel.hide();self.alert=Alert()
        self.announced=set();self.was_seen=False
        self.approach=0.;self.search=0.;self.last=(0,0);self.assign()
        self.calls=[];self.clock=0;self.bins={};self.ride=None;self.boarded=0
        self.retry=0;self.grace=0;self.tip=0.;self.radio=0.;self.street=""
    def playing(self):
        a=self.a
        return a.playing and not (a.crossing or a.interiors.active or a.gameover or a.fly or a.directory or a.atlas is not None or a.resume_time)
    def report(self,reason,amount=1,cap=5):
        if not self.playing() or self.grace:return
        before=self.alert.level
        self.alert.report(reason,amount,cap)
        self.last=(self.a.x,self.a.y)
        self.search=0.
        if before<2<=self.alert.level:
            self.approach=7.;self.tip=self.clock+8.
            self.broadcast('CALL')
        for u in self.units:
            if u.sent:u.timer=0
    def broadcast(self,source):
        x,y=self.last
        road=min(self.g['named'](x,y),key=lambda r:self.g['dist'](x,y,r))
        self.street=source+' / '+self.g['short'](road[5]).upper()[:21]
        self.radio=self.clock+3.7
    def witness(self):
        a=self.a
        if self.clock<self.tip or a.cover or a.tree or a.alt>2 or a.sneaking:return
        self.tip=self.clock+.6
        if hypot(a.x-self.last[0],a.y-self.last[1])<9:return
        for p in a.street_life.people:
            if p.route and hypot(a.x-p.x,a.y-p.y)<10 and self.visible(p.x,p.y,a.x,a.y):
                self.last=(a.x,a.y)
                self.alert.hidden=self.search=0.
                self.tip=self.clock+12
                self.broadcast('TIP')
                break
    def demo(self):
        if self.playing():self.report('Practice alert')
    def meow(self):
        if not self.playing() or self.a.cover or self.grace:return
        self.calls=[t for t in self.calls if self.clock-t<=6]+[self.clock]
        if len(self.calls)>=4:
            self.calls.clear()
            self.report('Noise complaint')
            self.alert.hidden=0.
    def rattle(self,x,y):
        if self.bins.get((x,y),0)>self.clock:return
        self.bins[x,y]=self.clock+12
        self.report('Trash can disturbance')
    def visible(self,x,y,X,Y):
        n=max(1,ceil(hypot(X-x,Y-y)/.65))
        return all(not self.g['blocked'](x+(X-x)*i/n,y+(Y-y)*i/n,.13,skip_perches=True) for i in range(1,n))
    def clear(self,x,y):
        return self.a.allowed(x,y) and not self.g['blocked'](x,y,.32) and not self.g['on_fence'](x,y)
    def route(self,x,y,X,Y):
        # Replan a short local path, even when the last sighting was on a roof.
        def valid(p,q):
            u,v=p;r,s=q
            return self.clear(r,s) and self.clear((u+r)/2,(v+s)/2)
        def h(p):return hypot(p[0]-X,p[1]-Y)
        start=(x,y);heap=[(h(start),start)];came={start:None};cost={start:0};best=start
        for _ in range(95):
            if not heap:break
            _,p=heappop(heap)
            if h(p)<h(best):best=p
            if h(p)<.78:break
            for u,v in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)]:
                q=p[0]+u,p[1]+v;d=cost[p]+hypot(u,v)
                if d>=cost.get(q,1e5) or not valid(p,q):continue
                cost[q]=d;came[q]=p;heappush(heap,(d+1.24*h(q),q))
        path=[]
        while best!=start:
            path.append(best);best=came[best]
        return path[::-1]
    def stations(self):
        # Sample actual sidewalk vertices once per neighborhood, not every frame.
        a=self.a;table=a.street_life.table
        points=set()
        for i in table.candidates(a.x,a.y):
            for k in range(1,table.trips[i][2]-1):
                x,y,_,site=table.point(i,k)
                if site==-2 and abs(x-a.x)<125 and abs(y-a.y)<125:
                    points.add((round(x,2),round(y,2)))
        if len(points)<12:
            for radius in (22,42,68,85):
                for i in range(16):
                    points.add((a.x+radius*cos(i*pi/8),a.y+radius*sin(i*pi/8)))
        return sorted(points)
    def prepare(self):
        a=self.a
        if self.anchor is None or hypot(a.x-self.anchor[0],a.y-self.anchor[1])>65:
            self.anchor=a.x,a.y
            self.points=self.stations()
        for u in self.units[:]:
            if hypot(a.x-u.x,a.y-u.y)>135 and not u.sent:
                self.units.remove(u);u.node.removeNode()
        if len(self.units)==4 or self.clock<self.retry:return
        self.retry=self.clock+2
        for j,radius in enumerate((19,32,44,57)):
            if any(u.slot==j for u in self.units):continue
            choices=sorted(self.points,key=lambda p:abs(hypot(p[0]-a.x,p[1]-a.y)-radius))
            for x,y in choices:
                d=hypot(x-a.x,y-a.y)
                if d<(65 if self.started else 13) or d>110:continue
                if any(hypot(x-u.x,y-u.y)<12 for u in self.units):continue
                if self.clear(x,y):break
            else:continue
            u=Unit(self,j==1,max(0,j-1))
            u.slot=j;u.sent=False;u.x=x;u.y=y;u.goal=(x,y)
            u.home=(x,y);u.until=0;u.draw(0,-1,0)
            self.units.append(u)
        self.started=True
    def patrol(self,u,dt):
        if self.clock>=u.until or hypot(u.x-u.goal[0],u.y-u.goal[1])<1:
            choices=[p for p in self.points if hypot(p[0]-u.home[0],p[1]-u.home[1])<32
                     and 9<hypot(p[0]-u.x,p[1]-u.y)<24]
            self.rng.shuffle(choices)
            u.goal=next((p for p in choices if self.clear(*p) and self.visible(u.x,u.y,*p)),u.home)
            u.until=self.clock+19;u.timer=0
        self.move(u,dt,False,u.goal)
    def assign(self):
        count,dog,_=TIERS[self.alert.level]
        humans=[u for u in self.units if not u.dog and (not hasattr(u,"guard") or u.guard.hp)]
        X,Y=self.last
        humans.sort(key=lambda u:(not u.sent,hypot(u.x-X,u.y-Y)))
        for u in self.units:
            sent=dog if u.dog else u in humans[:count]
            if sent!=u.sent:
                u.timer=0;u.until=0;u.path=[];u.sent=sent
                if sent and u.dog and self.bark:self.bark.play()
                if not sent:u.home=(u.x,u.y)
    def move(self,u,dt,seen,target):
        a=self.a;level=self.alert.level
        X,Y=target
        u.timer-=dt
        if u.timer<=0:
            u.timer=(.52 if u.sent else 2.4)+.08*u.number
            u.path=self.route(u.x,u.y,X,Y)
        x,y=u.path[0] if u.path else (u.x,u.y)
        if seen and hypot(X-u.x,Y-u.y)<1.4 and self.clear(X,Y):x,y=X,Y
        dx,dy=x-u.x,y-u.y;length=hypot(dx,dy)
        speed=((6.05+.23*level) if u.dog else 2.8+.38*level) if u.sent else 1.45
        step=min(length,dt*speed)
        k=step/max(.0001,length);nx=u.x+dx*k;ny=u.y+dy*k
        if not self.clear(nx,ny) or any(self.g['touches_car'](nx,ny,c.x,c.y,c.t) for c in a.traffic.cars):
            step=0
        elif any(v is not u and hypot(v.x-nx,v.y-ny)<.65 and hypot(v.x-u.x,v.y-u.y)>hypot(v.x-nx,v.y-ny) for v in self.units):
            step=0
        else:
            u.x,u.y=nx,ny
            if u.path and hypot(nx-u.path[0][0],ny-u.path[0][1])<.04:u.path.pop(0)
        u.draw(dx if step else X-u.x,dy if step else Y-u.y,step)
    def announce(self,actor,index):
        a=self.a
        if a.street_life.ttl>0:return
        lines=list(a.voices.lines.get(actor,{}))
        if index<len(lines) and (actor,index) not in self.announced:
            self.announced.add((actor,index))
            a.street_life.say(actor,lines[index])
    def update(self,dt):
        a=self.a;alert=self.alert
        if a.interiors.active or a.fly or a.gameover:
            self.root.hide()
            if alert.level:self.reset()
            return
        if not self.playing():
            self.root.hide();self.panel.hide();return
        self.root.show();self.clock+=dt;self.grace=max(0,self.grace-dt)
        if self.ride is not a.ride:self.ride=a.ride;self.boarded=0
        if a.ride and a.ride.speed>1 and self.boarded<3:
            self.boarded+=dt
            if self.boarded>=3:self.report('Car surfing',2,2)
        self.prepare()
        a.combat.guards(self,dt)
        self.assign()
        dog=TIERS[alert.level][1]
        tracked=False;close=False
        for u in self.units:
            if not u.guard.hp or u.guard.rest:continue
            if not u.sent:
                self.patrol(u,dt);continue
            d=hypot(a.x-u.x,a.y-u.y)
            view=(32 if u.dog else 25)*(.55 if a.sneaking else 1)
            if a.cover or a.tree or a.alt>2 or d>view:continue
            if self.visible(u.x,u.y,a.x,a.y):
                tracked=True
                if d<1.3 and a.alt<.64 and not a.ride:close=True
        if not alert.level:return
        if alert.level>=2:
            fetch=next((u for u in self.units if u.sent and u.dog and hypot(u.x-a.x,u.y-a.y)<19),None)
            if fetch and a.tree:self.announce('OFFICER FETCH',1)
            elif fetch and tracked:self.announce('OFFICER FETCH',2 if ('OFFICER FETCH',0) in self.announced else 0)
            elif not self.was_seen:self.announce('ANIMAL CONTROL',0)
            elif not tracked and self.search>1:self.announce('ANIMAL CONTROL',1)
        if tracked:
            self.was_seen=True
            self.last=(a.x,a.y);self.approach=self.search=0.
        else:
            self.search+=dt
            if alert.level>=2 and alert.level<5:self.witness()
            if alert.level==5 and not (a.tree or a.cover) and self.clock>=self.tip:
                self.witness();self.broadcast('CALL');self.tip=self.clock+4
        for u in self.units:
            if not u.sent or u.guard.rest or not u.guard.hp:continue
            X,Y=self.last
            if hypot(X-u.x,Y-u.y)<3:
                self.approach=0.
                if not tracked and self.search>1.5:
                    angle=u.slot*1.57+int(self.search/3)*2.4
                    X+=4*cos(angle);Y+=4*sin(angle)
            if close and hypot(a.x-u.x,a.y-u.y)<1.3:
                u.draw(a.x-u.x,a.y-u.y,0)
                u.node.setP(-12*min(1,alert.grab*2))
                for _,_,arm in u.legs:
                    if arm:arm.setP(68)
            else:self.move(u,dt,tracked,(X,Y))
        if close:close=a.combat.grab(self,dt)
        if self.approach>0:
            self.approach=max(0,self.approach-dt)
            alert.hidden=0.
        if alert.step(dt,tracked,close):
            if a.follow.active() and a.follow.c.phase in ('board','first','second','search','escape'):
                a.follow.retry();self.grace=3.;a.save_slot();return
            a.reset();a.x,a.y=-7.065,-17.59;a.safe_pos=(a.x,a.y)
            a.immunity=5;self.grace=6
            a.street_life.say('CAUGHT','Back home. You still have all your lives.' if a.lives==9 else 'Back home. No lives lost.')
            a.save_slot();return
        if not alert.level:
            if self.was_seen or ('ANIMAL CONTROL',0) in self.announced:self.announce('ANIMAL CONTROL',2)
            self.reset();a.notice('All clear');return
        self.panel.show()
        for i,p in enumerate(self.icons):
            p.setColor(*((1,.38 if tracked else .73,.19,1) if i<alert.level else (.27,.35,.4,1)))
        if close:msg=f'ESCAPE   {max(0,1.15-alert.grab):.1f}s'
        elif self.clock<self.radio and alert.level>=2:msg=self.street
        elif alert.flash:msg=alert.reason.upper()
        elif self.approach:msg='DISPATCHED TO REPORT'
        elif alert.level==5:msg='LOCKDOWN   /   ALL UNITS'
        elif tracked:msg='OFFICER FETCH' if dog else 'ANIMAL CONTROL'
        else:msg=('WARNING' if alert.level==1 else 'SEARCHING')+f'   {ceil(TIERS[alert.level][2]-alert.hidden)}s'
        self.label.setText(msg)
