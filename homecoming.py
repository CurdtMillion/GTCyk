"""Two matched shots for returning through a window or a low doorway."""
from math import atan2, hypot, pi, sin
from direct.gui.DirectFrame import DirectFrame
from direct.gui.OnscreenText import OnscreenText
from first_steps import smooth

def mix(p,q,t):
    return tuple(a+(b-a)*t for a,b in zip(p,q))

def walk(points,f):
    lengths=[hypot(x-u,y-v) for (x,y),(u,v) in zip(points,points[1:])]
    d=sum(lengths)*f
    for p,q,n in zip(points,points[1:],lengths):
        if n and d<=n:return mix(p,q,d/n),atan2(q[0]-p[0],p[1]-q[1])
        d-=n
    return points[-1],atan2(points[-1][0]-points[-2][0],points[-2][1]-points[-1][1])

class Travel:
    in_transit=True
    def __init__(self,a,room,entering,g):
        self.a=a;self.m=m=a.interiors;self.room=room;self.entering=entering;self.g=g
        self.t=0;self.switched=False;self.done=False
        self.spec=s=room.passage
        *via,self.walkway,self.window=s.outdoor(room.entrance)
        self.start=(a.x,a.y) if entering else (m.x,m.y)
        self.path=[self.start]
        if entering:
            if hypot(self.start[0]-self.walkway[0],self.start[1]-self.walkway[1])>1.65:
                self.path.extend(via)
            self.path.append(self.walkway)
        else:self.path.append(mix(s.landing,s.inside,.53))
        length=sum(hypot(x-u,y-v) for (x,y),(u,v) in zip(self.path,self.path[1:]))
        self.run=max(.25,min(1.4,length/3.4))
        self.cut=self.run+.77
        self.hud=(a.hud,a.nearest,a.help,a.map,a.banner.root,a.health,a.prompt_label,a.meter.root)
        if m.cards:m.cards.stop()
        a.clear_pose();a.sprinting=a.sneaking=a.catview=False
        a.keys.clear();a.street_life.hide()
        if a.mission:a.mission.hide()
        self.overlay=a.aspect2d.attachNewNode('passage');self.overlay.setBin('fixed',120)
        self.bars=[DirectFrame(parent=self.overlay,frameColor=(.02,.025,.04,1),frameSize=(-5,5,z,z+.115)) for z in (-1,.885)]
        self.hint=OnscreenText(parent=self.overlay,text='SPACE  /  A    SKIP',pos=(0,-.956),scale=.035,fg=(1,.93,.8,1))
        self.fade=DirectFrame(parent=self.overlay,frameColor=(.018,.022,.032,1),frameSize=(-5,5,-1,1))
        self.fade.setTransparency(True);self.fade.setBin('fixed',125)
        self.step(0)

    def transfer(self):
        if self.switched:return
        a=self.a;m=self.m
        a.grounded=True;a.v=a.alt=0
        if self.entering:
            a.x,a.y=self.room.entrance
            a.safe_pos=self.room.entrance
            m.enter(self.room)
        else:
            m.leave()
            a.x,a.y=self.walkway
            self.g['stream'](*self.walkway)
        self.switched=True

    def step(self,dt):
        if self.done:return
        a=self.a;m=self.m;s=self.spec
        self.t+=dt;t=self.t
        if t>=self.cut:self.transfer()
        if t>=self.cut+1.05:self.finish();return
        for n in self.hud:n.hide()
        for _,_,n in a.signs:n.hide()
        self.fade.setAlphaScale(1-smooth((abs(t-self.cut)-.035)/.15))
        indoor=bool(m.active)
        sill=s.inside if indoor else self.window
        ground=s.landing if indoor else self.walkway
        h=s.heights[int(indoor)]
        # The first half runs to the sill, the second starts there and drops inside.
        u,v=ground[0]-sill[0],ground[1]-sill[1]
        length=max(.001,hypot(u,v));u/=length;v/=length
        facing=atan2(u,-v)
        lean=0;a.v=0;a.moving=False
        if t<self.run:
            f=t/self.run
            (x,y),facing=walk(self.path,smooth(f))
            a.moving=f<.86
            z=-.055*sin(pi*max(0,(f-.75)*4))
        elif not self.switched:
            f=min(1,(t-self.run)/.68)
            x,y=mix(self.path[-1],sill,f)
            z=h*f+2.08*f*(1-f)
            a.v=(h+2.08*(1-2*f))/.68 if f<1 else 0
            facing+=pi;lean=15*sin(pi*f)
        else:
            f=min(1,(t-self.cut)/.71)
            x,y=mix(sill,ground,f)
            z=h*(1-f)+1.78*f*(1-f)
            a.v=(-h+1.78*(1-2*f))/.71 if f<1 else 0
            lean=-19*sin(pi*f)
            if f==1:z=-.065*sin(pi*smooth((t-self.cut-.71)/.22))
        if indoor:
            m.x,m.y=x,y;base=.025
        else:
            a.x,a.y=x,y;base=self.g['foot_level'](x,y)
        a.facing=facing;a.alt=z+(.025 if indoor else 0)
        a.kitty.update(a,dt);a.kitty.body.setP(lean)
        if z>.15:a.kitty.shadow.hide()
        reach,side=(3.32,1.53) if indoor else (4.15,2.68)
        a.camera.setPos(sill[0]+u*reach+v*side,-sill[1]-v*reach+u*side,base+1.27)
        a.camera.lookAt(x,-y,base+.43+.77*z)
        if not indoor:a.sky.setPos(a.camera.getPos())

    def finish(self):
        if self.done:return
        self.done=True;self.transfer()
        a=self.a;m=self.m
        a.v=0;a.grounded=True;a.moving=False
        if self.entering:
            m.x,m.y=pos=self.spec.landing
            sill=self.spec.inside
            a.alt=m.top(*pos)
        else:
            pos=self.walkway
            if self.g['blocked'](*pos) or not a.allowed(*pos):pos=self.room.entrance
            a.x,a.y=pos;a.safe_pos=pos;sill=self.window;a.alt=0
        a.yaw=a.facing=atan2(pos[0]-sill[0],sill[1]-pos[1]);a.pitch=-12
        a.kitty.body.setP(0);a.keys.clear();a.action_keys={'e'}
        self.overlay.removeNode()
        for n in self.hud:n.show()
        if self.entering:
            for n in (a.map,a.help,a.banner.root):n.hide()
        a.prompt_label.hide();a.interaction_prompt.alpha=0.
        a.immunity=max(a.immunity,3.);a.crossing=None;a.centered=False
        a.advance(0,0);a.save_slot()
