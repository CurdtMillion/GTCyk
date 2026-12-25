"""Street life. World coordinates are metres east and south."""
from math import atan2, degrees, hypot, sin, cos
from random import Random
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
        self.people=[];self.reset()
    def reset(self):
        self.anchor=None;self.pending=[];self.time=0
        for p in self.people:p.node.hide();p.route=None
        self.hide()
    def hide(self):
        self.root.hide();self.label.hide();self.ttl=0
    def say(self,name,line):
        self.label.setText('  '+name+'   /   '+line+'  ')
        self.label.setScale(min(.047,1.86*self.a.getAspectRatio()/self.label.textNode.getWidth()))
        self.label.show();self.ttl=4.5
    def actions(self):
        a=self.a
        if self.root.isHidden() or a.ride or a.alt>.4 or not a.grounded:return
        for p in self.people:
            if not p.route:continue
            d=hypot(p.x-a.x,p.y-a.y)
            if d<1.95:yield d,'Greet '+p.name,p.greet
    def clear(self,x,y):
        g=self.g
        if g['blocked'](x,y,.32) or g['on_fence'](x,y):return False
        for a,b,u,v,length,w in g['curbs'].get(g['prop_key'](x,y),()):
            if -.45<(x-a)*u+(y-b)*v<length+.45 and abs((y-b)*u-(x-a)*v)<w+.55:return False
        return True
    def lane(self,s,side):
        x,y,b,c,w,_=s
        length=hypot(b-x,c-y)
        u,v=(b-x)/length,(c-y)/length
        x+=side*v*(w+2.9);y-=side*u*(w+2.9)
        # Keep the stretch between the porch and the lookout clear for Whiskers.
        if abs(x+7)<1.5 and abs(b+side*v*(w+2.9)+7)<1.5 and min(y,c)<-7 and max(y,c)>-55:return
        best=start=0;offset=0
        for i in range(1,int(length*2)):
            if not self.clear(x+i*.5*u,y+i*.5*v):start=i+1
            elif i-start>best:best=i-start;offset=start
        if best<20:return
        return x+u*offset*.5,y+v*offset*.5,u,v,best*.5
    def update(self,dt):
        a=self.a;g=self.g
        if a.interiors.active or a.crossing or a.fly or a.gameover:self.hide();return
        if a.directory or a.atlas is not None:self.label.hide();return
        self.root.show();self.ttl-=dt
        if self.ttl<=0:self.label.hide()
        if not self.anchor or hypot(a.x-self.anchor[0],a.y-self.anchor[1])>30:
            self.anchor=a.x,a.y
            roads=[s for s in g['nearby'][g['cell'](a.x,a.y)] if s[4] in (4.1,g['LINCOLN_W'])
                   and g['dist'](a.x,a.y,s)<90 and hypot(s[2]-s[0],s[3]-s[1])>12]
            self.pending=[(s,k) for s in roads for k in (-1,1)]
            self.pending.sort(key=lambda item:g['dist'](a.x,a.y,item[0])+self.rng.random()*22,reverse=True)
        for p in self.people:
            if p.route:p.tick(dt)
        cap=10 if 360<=a.minutes<1260 else 3
        if cap==3:
            for p in self.people[3:]:
                if p.route and hypot(p.x-a.x,p.y-a.y)>44:
                    p.route=None;p.node.hide()
        self.time-=dt
        if self.time>0 or not self.pending:return
        self.time=.11
        live=[p for p in self.people if p.route]
        if len(live)>=cap:return
        route=self.pending.pop()
        if any(p.route==route for p in live):return
        lane=self.lane(*route)
        if not lane:return
        x,y,u,v,length=lane
        pos=self.rng.uniform(.12,.88)*length
        d=hypot(x+u*pos-a.x,y+v*pos-a.y)
        if d<5 or d>102:return
        p=next((p for p in self.people if not p.route),None)
        if p is None:
            p=Walker(self,len(self.people));self.people.append(p)
        p.route=route;p.lane=lane;p.pos=pos;p.pause=0;p.attention=0;p.sign=self.rng.choice((-1,1))
        p.tick(0)
class Walker:
    def __init__(self,life,i):
        self.life=life;self.route=None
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
        lines=("Hey, sunshine! Who let you out?", "Well, hello there, little one.",
               "Careful crossing Roche, kitty." if hypot(self.x,self.y)<90 else "Watch those cars, okay?",
               "You look like you know where you're going.")
        if self.life.a.story and self.life.a.welcome==5:
            lines+=("That white van was here before breakfast again.",)
        self.last=self.life.rng.choice([line for line in lines if line!=self.last])
        self.life.say(self.name,self.last)
    def tick(self,dt):
        a=self.life.a
        x,y,u,v,length=self.lane
        self.x=x+u*self.pos;self.y=y+v*self.pos
        d=hypot(self.x-a.x,self.y-a.y)
        if d>115:self.node.hide();self.route=None;return
        if a.call_time>.55 and d<5 and a.alt<2:self.attention=max(self.attention,1.6)
        self.attention=max(0,self.attention-dt)
        self.pause=max(0,self.pause-dt)
        moving=not self.attention and not self.pause and d>.95
        if moving:
            self.pos+=self.sign*dt*self.speed
            if self.pos<=0 or self.pos>=length:
                self.pos=max(0,min(length,self.pos));self.sign*=-1;self.pause=self.life.rng.uniform(.7,3)
            self.phase+=self.speed*dt*4.7
        self.x=x+u*self.pos;self.y=y+v*self.pos
        angle=atan2(a.x-self.x,self.y-a.y) if self.attention or d<=.95 else atan2(u*self.sign,-v*self.sign)
        self.node.setH(-degrees(angle))
        z=self.life.g['land'](self.x,self.y)+.078
        self.node.setPos(self.x,-self.y,z);self.node.show()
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
        a.street_life.say('BIG WHISKERS',self.last)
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
