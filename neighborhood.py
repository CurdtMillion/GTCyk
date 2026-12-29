"""Street life. World coordinates are metres east and south."""
from math import atan2, degrees, hypot, sin, cos
from random import Random
from footpaths import Timetable, start, advance
from direct.gui.OnscreenText import OnscreenText

LINES={
 1:("Finch always taps twice. Once to wake you, once to be annoying.",
    "North on Roche. Check the pole down low, about nose height.",
    "If that dog asks, you never saw me.",
    "I keep thinking I hear his tag. Turns out your mailbox rattles."),
 2:("West, huh? Finch used to climb that tree to watch the trucks.",
    "He'd sit up there all morning. Said the birds were better than TV.",
    "Try the east side of the trunk. The fence is a lousy place to land.",
    "That flash in the branches... was it brass?"),
 5:("Finch and I used to race the paperboy. We let him win on Sundays.",
    "Keep an eye out for a white van. Especially around dawn.",
    "I washed that tag twice. Still smells like paint.",
    "You've got a good window there, Princess. You see things I miss.",
    "I told the birds this was your yard too. They took it pretty hard.",
    "The first green paw I ever saw was beside a bowl of warm milk.",
    "Go sit a while. If the van comes back, I'll wake you.")
}
class StreetLife:
    def __init__(self,a,g):
        self.a=a;self.g=g;self.rng=Random()
        self.root=a.render.attachNewNode('sidewalk residents')
        self.label=OnscreenText(parent=a.a2dBottomCenter,pos=(0,.35),scale=.046,
            fg=(1,.96,.8,1),bg=(.035,.045,.065,.94),mayChange=True)
        self.label.setBin('fixed',80)
        self.people=[];self.table=Timetable();self.reset()
    def reset(self):
        self.anchor=None;self.pending=[];self.time=0
        self.finished=set();self.return_after={};self.previous=None
        self.a.traffic.pedestrians=[]
        for p in self.people:p.node.hide();p.route=None
        self.hide()
    def hide(self):
        self.a.voices.stop(self)
        self.root.hide();self.label.hide();self.ttl=0
    def say(self,name,line,destination=''):
        clip=self.a.voices.play(self,name,line)
        label=name+('  >  '+destination if destination else '')
        self.label.setText('  '+label+'   /   '+line+'  ')
        self.label.setScale(min(.047,1.86*self.a.getAspectRatio()/self.label.textNode.getWidth()))
        self.label.show();self.ttl=max(4.5,clip.length()+.3 if clip else 0)
        return clip
    def actions(self):
        a=self.a
        if self.root.isHidden() or a.ride or a.alt>.4 or not a.grounded:return
        for p in self.people:
            if not p.route or p.cross:continue
            d=hypot(p.x-a.x,p.y-a.y)
            if d<1.95:yield d,'Greet '+p.name,p.greet
    def update(self,dt):
        a=self.a
        if a.interiors.active or a.crossing or a.fly or a.gameover:
            self.hide();a.traffic.pedestrians=[];return
        if a.directory or a.atlas is not None:self.a.voices.stop(self);self.label.hide();self.ttl=0;return
        if self.previous is not None and (a.minutes<self.previous or a.minutes-self.previous>5):
            self.reset()
        self.previous=a.minutes
        self.root.show();self.ttl-=dt
        if self.ttl<=0:self.label.hide()
        for p in self.people:
            if p.route:p.tick(dt)
        a.traffic.pedestrians=[(p.x,p.y) for p in self.people if p.route and p.cross]
        self.time-=dt
        if self.time>0:return
        self.time=.45
        if not self.anchor or hypot(a.x-self.anchor[0],a.y-self.anchor[1])>36:
            self.anchor=a.x,a.y
            self.pending=self.table.candidates(a.x,a.y)
        live=[p for p in self.people if p.route]
        cap=10 if 360<=a.minutes<1320 else 3
        if len(live)>=cap:return
        reserved={j%10 for j,at in self.return_after.items() if (j,-1) not in self.finished and a.minutes<=at+5}
        if 465<=a.minutes<=500 and hypot(a.x,a.y)<140:reserved.add(3)
        choices=[]
        for i in self.pending:
            if i%10 in reserved and i!=6513 and i not in self.return_after:continue
            if any(p.route==i+1 for p in live):continue
            now=a.minutes
            if i in self.return_after:
                if now<self.return_after[i]:continue
                now=self.table.plan(i)[2]+now-self.return_after[i]
            loc=self.table.locate(i,now)
            if not loc or (i,loc[3]) in self.finished:continue
            x,y,index,sign=loc
            if any(abs(self.table.point(i,k)[0]+9.27)<.1 and abs(self.table.point(i,k)[1]+15.58)<.1
                   for k in (0,self.table.trips[i][2]-1)):continue
            distance=hypot(x-a.x,y-a.y)
            if distance>104:continue
            if distance<6 and index not in (0,self.table.trips[i][2]-1):continue
            choices.append((distance-(200 if i in self.return_after or i==6513 else 0),i,loc))
        for distance,i,loc in sorted(choices):
            if any(hypot(p.x-loc[0],p.y-loc[1])<2.2 for p in live):continue
            p=next((p for p in self.people if not p.route and p.style==i%10),None)
            if p is None:
                if any(p.style==i%10 for p in live):continue
                p=Walker(self,i%10);self.people.append(p)
            start(p,i,loc)
            break

class Walker:
    def __init__(self,life,i):
        self.life=life;self.route=None;self.style=i;self.ux=0.;self.uy=0.;self.side=0.
        self.name=('Jo','Wes','Nell','Cal','June','Ray','Bea','Eli','Max','Lou')[i]
        self.speed=life.rng.uniform(1.05,1.55);self.phase=i;self.last=''
        g=life.g
        self.node=life.root.attachNewNode(self.name)
        self.node.setScale(.92+i%4*.04)
        self.limbs=[]
        skin=('d59870','93583e','f0bc91','704534','bc8057')[i%5]
        hair=('47362e','28232c','693f2a','cbc1b2')[i%4]
        shirt=('ca5742','439486','d39d3d','6374af','a45077')[i%5]
        pants=('253545','403c49','565966')[i%3]
        box=g['box'];sphere=g['round_shape'];old=g.get('mesh')
        def part(parent,x,y,z,draw):
            g['mesh']=g['Mesh']();draw()
            n=g['mesh'].finish();n.reparentTo(parent);n.setPos(x,y,z)
            return n
        def torso():
            sphere(0,0,[(.79,.15),(.94,.185),(1.27,.215),(1.39,.18),(1.43,.09)],shirt,10)
            box(0,0,1.39,.14,.14,.13,skin)
            sphere(0,0,[(1.46,.075),(1.51,.123),(1.64,.14),(1.72,.11),(1.76,.02)],skin,10)
            sphere(0,.017,[(1.63,.145),(1.72,.14),(1.78,.082),(1.8,0)],hair,10)
            for side in (-1,1):box(side*.049,-.129,1.585,.025,.014,.028,'322d2d')
            box(0,-.139,1.55,.037,.04,.048,skin)
            if i%3==0:
                box(0,-.12,1.65,.266,.21,.026,shirt)
                sphere(0,0,[(1.65,.153),(1.76,.124),(1.81,0)],shirt,10)
            elif i%3==2:box(0,.098,1.36,.245,.12,.31,hair)
        try:
            self.core=part(self.node,0,0,0,torso)
            for side in (-1,1):
                def leg():
                    box(0,0,-.775,.141,.16,.777,pants)
                    box(0,-.045,-.84,.15,.266,.105,'302f34')
                    box(0,-.045,-.85,.152,.268,.027,'ddd4bc')
                def arm():
                    box(0,0,-.31,.119,.15,.34,shirt)
                    box(0,0,-.62,.09,.105,.33,skin)
                    box(0,0,-.69,.096,.115,.105,skin)
                self.limbs.append((side,part(self.node,side*.096,0,.85,leg),part(self.node,side*.248,0,1.32,arm)))
        finally:g['mesh']=old
    def greet(self):
        self.attention=4
        destination=self.life.table.trips[self.route-1][0]
        if self.last and self.last.startswith(("I'm","Heading")):
            lines=["You again! How far are you following me?", "Watch those paws near the curb."]
            if self.life.a.story and self.life.a.welcome==5:
                lines.append("I saw that white van before breakfast again.")
            self.last=self.life.rng.choice(lines)
        elif self.sign<0:
            self.last="Heading home. Walk with me a while?"
        elif destination:
            self.last="I'm running an errand. Coming along?"
        else:
            self.last="I'm visiting a friend. They have a cat, too."
        self.life.say(self.name,self.last,destination if self.last.startswith("I'm running") else '')
    def tick(self,dt):
        a=self.life.a
        if getattr(self,'panic',0)>0:
            self.panic-=dt;self.attention=0
            dt*=1.85
        step=advance(self,dt)
        if step is None:return
        u,v,moving,d=step
        angle=atan2(a.x-self.x,self.y-a.y) if self.attention or d<=.95 and not self.cross else atan2(u,-v)
        self.node.setH(-degrees(angle))
        z=self.life.g['land'](self.x,self.y)+.078
        z=max(z,self.life.g['floor_height'](self.x,self.y)+.01,self.life.g['asphalt'](self.x,self.y)+.015)
        self.side+=min(1,dt*8)*(self.pass_side-self.side)
        self.node.setPos(self.x-self.uy*self.side,-self.y-self.ux*self.side,z);self.node.show()
        swing=sin(self.phase) if moving else 0
        self.core.setZ(-.023*swing*swing)
        for side,leg,arm in self.limbs:
            leg.setP(19*side*swing);arm.setP(-14*side*swing)
            leg.setZ(.85-.027*swing*swing+.045*max(0,side*cos(self.phase)) if moving else .85)

class Patrol:
    def __init__(self,m):
        self.m=m;self.rng=Random();self.bags={}
        self.reset()
    def reset(self):
        self.x=-6.9;self.y=self.goal=-15.65;self.wait=0;self.speed=0
        self.chat=0;self.depart=0;self.last=None
    def depart_home(self):
        self.reset()
        self.goal=-34.;self.speed=5.4;self.depart=1.4
    def chat_here(self):
        a=self.m.a
        phase=2 if a.welcome==3 else a.welcome
        if phase not in LINES or self.chat>2.4:return
        bag=self.bags.setdefault(phase,[])
        if not bag:
            bag.extend(LINES[phase]);self.rng.shuffle(bag)
            if bag[-1]==self.last:bag.reverse()
        self.last=bag.pop();self.chat=4.6
        if a.street_life.say('BIG WHISKERS',self.last):return
        sounds=[sound for (actor,clip),sound in self.m.sounds.items() if actor=='BIG WHISKERS' and clip.startswith('corner_')]
        if sounds:self.rng.choice(sounds).play()
    def tick(self,dt):
        m=self.m;a=m.a
        self.chat=max(0,self.chat-dt);self.depart=max(0,self.depart-dt)
        if a.welcome==4:
            self.chat=self.wait=0;self.goal=-15.65;self.speed=4.8
        d=hypot(a.x+6.9,a.y-self.y)
        watch=self.chat>0 or (d<2.1 and a.alt<1 and not self.depart and a.welcome!=4)
        if not watch:self.wait=max(0,self.wait-dt)
        if self.goal==self.y and not self.wait and not watch and a.welcome!=4:
            self.goal=self.rng.choice([y for y in (-8.,-15.65,-24.,-34.,-44.) if abs(y-self.y)>7])
            self.speed=self.rng.uniform(1.3,2.7)
        old=self.y;oldx=self.x
        if not watch and not self.wait:
            self.y+=max(-dt*self.speed,min(dt*self.speed,self.goal-self.y))
            if abs(self.y-self.goal)<.001:
                self.y=self.goal;self.wait=self.rng.uniform(1.8,4.5)
        # Arc around the window landing spot as he breaks into a run.
        self.x=-6.9
        if self.depart:
            self.x+=.55*sin(min(1,(-15.65-self.y)/4)*3.14159265)
        if d>85:m.actor.body.hide();m.actor.shadow.hide();return
        moving=self.y!=old
        m.pose(dt,self.x,self.y,mode='' if moving else 'sit',walking=moving,
               heading=atan2(self.x-oldx,old-self.y) if moving else None,
               running=moving and self.speed>3)
