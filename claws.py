"""Claws Out. Gameplay timers use simulation time only."""
from math import hypot,sin,cos,pi
from direct.gui.OnscreenText import OnscreenText
from panda3d.core import Filename
from pathlib import Path

STEPS=[('dodge','Dodge sideways','V','LB + B'),('combo','Land three quick practice swipes','Left click x3','LB + X x3'),
       ('hiss','Hiss to stun nearby officers','K','LB + RB'),('bite','Practice a close bite','Right click','LB + Y'),
       ('pounce','Jump and strike in the air','Space, left click','A, LB + X')]
def damage(n,collar):
    return round(n*.75) if collar else n

class Guard:
    def __init__(self,dog):
        self.maxhp=self.hp=165 if dog else 85
        self.rest=self.down=self.fade=0.
    def hit(self,n,stun,down=False):
        self.hp=max(0,self.hp-n)
        self.rest=max(self.rest,stun)
        if down or not self.hp:self.down=self.rest
        if not self.hp:self.fade=4.

class Combat:
    def __init__(self,a):
        self.a=a
        self.label=OnscreenText(parent=a.aspect2d,pos=(0,.62),scale=.047,fg=(1,.86,.53,1),bg=(.02,.05,.08,.91),mayChange=True)
        self.label.hide()
        path=Path(__file__).parent/'assets/audio/animals/yk/hiss.wav'
        self.hiss=a.loader.loadSfx(Filename.fromOsSpecific(str(path))) if path.exists() else None
        self.load(None)
    def load(self,data,legacy=False):
        self.collar=legacy if type(data)!=int else data==6
        self.step=data if type(data)==int and 0<=data<6 else -1
        self.reset()
    def save(self):
        return 6 if self.collar else self.step
    def reset(self):
        self.dodge=self.anim=self.lock=self.combo=self.window=self.cool=self.bite=self.high=0
        self.diving=False
        self.label.hide()
    def teach(self):
        self.step=0
        self.a.save_slot()
    def reward(self):
        self.collar=True
        self.step=-1
        self.a.save_slot()
        self.a.notice('Claws Out   /   Reinforced collar equipped')
    def practice(self,act):
        if 0<=self.step<len(STEPS) and STEPS[self.step][0]==act:
            self.step+=1
            self.a.save_slot()
    def hint(self):
        if self.step==5:return 'Return to Whiskers for your collar'
        if self.step<0:return 'Meet Whiskers on Roche'
        _,s,k,b=STEPS[self.step]
        return s+'    /    '+(b if self.a.pad.slot is not None else k)
    def act(self,key):
        a=self.a
        if not a.wanted.playing() or a.cover or a.tree or self.dodge:return
        a.clear_pose()
        if key=='dodge':
            if self.lock or not a.grounded:return
            u,v=a.pad.move
            if a.keys.intersection('wasd'):
                u=int('d' in a.keys)-int('a' in a.keys)
                v=int('w' in a.keys)-int('s' in a.keys)
            if not (u or v):u=1
            n=hypot(u,v)
            self.vector=((u*cos(a.yaw)+v*sin(a.yaw))/n,(u*sin(a.yaw)-v*cos(a.yaw))/n)
            self.lock=1.2;self.dodge=.27;a.wanted.alert.grab=0
        elif key=='hiss':
            if self.cool:return
            self.cool=6
            if self.hiss:self.hiss.play()
            self.strike(0,1.8,3.6)
        elif key=='swipe' and not a.grounded:
            if self.diving:return
            self.diving=True;self.high=max(self.high,a.alt)
            a.v=min(a.v,-2.5)
            return
        else:
            if self.anim>0 or not a.grounded or (a.alt>.75 and not a.on_vehicle()):return
            if key=='bite':
                if self.bite:return
                self.bite=2.2
                self.strike(46,.65,1.45)
            else:
                self.combo=self.combo%3+1 if self.window else 1
                self.window=.78
                if self.combo==3:key='combo'
                self.strike(38 if key=='combo' else 19,1.3 if key=='combo' else .22,1.95,key=='combo')
        self.practice(key)
        self.kind=key;self.anim=.22
    def strike(self,n,stun,radius,down=False):
        a=self.a;w=a.wanted
        if self.step>=0 and not w.alert.level:return
        elevated=a.on_vehicle()
        if a.alt>.8 and not elevated:return
        targets=[]
        for u in w.units:
            d=hypot(a.x-u.x,a.y-u.y)
            # Measure reach to the upper body, including the height of the van.
            if elevated and n:
                height=w.g['foot_level'](a.x,a.y)+a.alt-w.g['foot_level'](u.x,u.y)
                d=hypot(d,max(0,height-(.68 if u.dog else 1.5)))
            if u.guard.hp and d<=radius and w.visible(u.x,u.y,a.x,a.y):
                targets.append((d,u))
        if not targets:return
        targets.sort(key=lambda item:item[0])
        if n and not down:targets=targets[:1]
        for _,u in targets:
            u.guard.hit(n,stun*(.58 if u.dog else 1),down)
        w.alert.grab=0
        if n:
            u=targets[0][1]
            from math import atan2
            a.facing=atan2(u.x-a.x,a.y-u.y)
            w.report('Officer down' if any(not u.guard.hp for _,u in targets) else 'Officer attacked',2 if w.alert.level<2 else 1)
            for p in a.street_life.people:
                if p.route and hypot(p.x-a.x,p.y-a.y)<12:p.panic=4
    def tick(self,dt):
        a=self.a
        for k in ('lock','cool','bite','anim','window','dodge'):
            setattr(self,k,max(0,getattr(self,k)-dt))
        if not a.grounded:self.high=max(self.high,a.alt)
        else:
            if self.diving and (a.alt<.75 or a.on_vehicle()) and not a.tree:
                self.strike(95 if self.high>=1.35 else 55,2,2.3,True)
                self.practice('pounce')
            self.high=0;self.diving=False
        if self.dodge:a.kitty.body.setP(-12)
        if self.diving:a.kitty.body.setP(-28)
        if self.anim:
            # Short wind-up, rapid extension and a soft return.
            t=1-self.anim/.22
            f=min(t/.38,(1-t)/.62)
            f=f*f*(3-2*f)
            if self.kind in ('bite','hiss'):a.kitty.head.setP((-38 if self.kind=='bite' else 34)*f)
            if self.kind in ('swipe','combo'):
                for leg,s,k in a.kitty.legs:
                    if k==1 and (self.kind=='combo' or s==(-1 if self.combo%2 else 1)):
                        leg.setP(leg.getP()*(1-f)+104*f)
                        leg.setX(leg.getX()+s*.055*f)
                        leg.setY(leg.getY()+.10*f)
                a.kitty.head.setR(8*f*(-1 if self.combo%2 else 1))
    def guards(self,w,dt):
        a=self.a;nearest=10;self.label.hide()
        for u in w.units[:]:
            b=u.guard
            b.rest=max(0,b.rest-dt);b.down=max(0,b.down-dt)
            if not b.hp:
                b.fade-=dt
                if b.fade<=0:
                    w.units.remove(u);u.node.removeNode();continue
            u.node.setP(0)
            u.node.setR(85 if not b.hp or b.down else 12 if b.rest else 0)
            d=hypot(u.x-a.x,u.y-a.y)
            if d>=nearest or not b.hp or not (u.sent or b.rest):continue
            nearest=d
            title='FETCH' if u.dog else 'ANIMAL CONTROL'
            self.label.setText('  '+title+'   '+str(b.hp)+' / '+str(b.maxhp)+'   '+('STUNNED' if b.rest else ' ')+'  ')
            self.label.show()
    def grab(self,w,dt):
        if self.dodge:return False
        t=w.alert.grab
        self.label.setText('  GRAB!   Dodge or strike    /    '+str(round(max(0,1.15-t),1))+' s  ')
        self.label.show()
        if t<.72<=t+dt:
            a=self.a
            a.hp=max(1,a.hp-damage(20,self.collar))
            a.heal_delay=8
        return True
