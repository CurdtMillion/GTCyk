"""A window jump, followed once per Story by a neighborhood reveal."""
import time
from math import sin,cos,pi,atan2
from direct.gui.DirectGui import DirectFrame
from direct.gui.OnscreenText import OnscreenText

def smooth(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)

class Crossing:
    def __init__(self,a,world):
        self.a=a
        self.g=world
        self.spoken=None
        a.voices.stop()
        self.first=a.story and not a.seen_outside
        self.t=0.
        self.out=False
        m=a.interiors
        self.start=m.x,m.y,a.alt
        if m.cards:m.cards.stop()
        a.clear_pose()
        a.sneaking=a.sprinting=a.catview=False
        self.view=a.camLens.getFov()
        self.near=a.camLens.getNear()
        self.overlay=a.aspect2d.attachNewNode('first steps')
        self.overlay.setBin('fixed',120)
        self.bars=[DirectFrame(parent=self.overlay,frameColor=(.024,.024,.037,1),
            frameSize=(-6,6,z,z+.123)) for z in (-1,.877)]
        self.fade=DirectFrame(parent=self.overlay,frameColor=(.02,.021,.028,1),frameSize=(-6,6,-1,1))
        self.fade.setTransparency(True)
        self.fade.setBin('fixed',124)
        self.title=OnscreenText(parent=self.overlay,text='',pos=(0,-.63),scale=.089,
            fg=(1,.79,.32,1),shadow=(0,0,0,1),mayChange=True)
        self.sub=OnscreenText(parent=self.overlay,text='',pos=(0,-.754),scale=.048,
            fg=(1,.965,.865,1),shadow=(0,0,0,1),mayChange=True)
        self.skip=OnscreenText(parent=self.overlay,text='SPACE  /  A     SKIP',pos=(0,-.957),
            scale=.034,fg=(1,.9,.73,1))
        self.hud=[a.hud,a.help,a.nearest,a.health,a.map,a.prompt_label,a.banner.root,a.meter.root]
        self.hide()
        self.step(0)

    def hide(self):
        for n in self.hud:n.hide()
        for _,_,n in self.a.signs:n.hide()

    def outside(self):
        if self.out:return
        self.out=True
        a=self.a
        a.interiors.leave()
        self.hide()
        a.catview=False
        self.porch=(a.x,a.y)
        if a.story and not a.welcome:
            if a.mission is None:
                from welcome import Welcome
                a.mission=Welcome(a,self.g)
            a.mission.watch_window(0)
        a.yaw=a.facing=pi
        a.pitch=-9
        self.g['stream'](a.x,a.y)
        self.z=self.g['floor_height'](a.x,a.y)
        a.camLens.setFov(*self.view)

    def caption(self,title,line,alpha):
        if alpha>.03 and self.spoken!=line:
            self.spoken=line
            self.a.voices.play(self,'NARRATOR',line)
        for item,text in ((self.title,title),(self.sub,line)):
            if item.getText()!=text:item.setText(text)
            item.setAlphaScale(alpha)

    def step(self,dt):
        a=self.a
        self.t+=dt
        t=self.t
        m=a.interiors
        cam=a.camera
        if t<1.65:
            x,y,z=self.start
            u=smooth(t/.48)
            m.x=x+(-4-x)*u
            m.y=y+(-3.68-y)*u
            a.alt=z+(.025-z)*u
            a.moving=t<.46
            a.facing=atan2(-4-x,y+3.68)*(1-u)
            a.v=0.
            if t>=.48:
                f=min(1,(t-.48)/.62)
                m.y-=.92*f
                a.alt=.025+1.025*f+1.74*f*(1-f)
                a.v=(2.765-3.48*f)/.62 if f<1 else 0
            a.kitty.update(a,dt)
            a.kitty.body.setP(-10*sin(pi*smooth((t-.25)/.25))+8*sin(pi*smooth((t-.5)/.58)))
            if t>.5:a.kitty.shadow.hide()
            cam.setPos(-2.36,-m.y-1.34,1.14+.49*u)
            cam.lookAt(m.x,-m.y,.47+a.alt*.84)
            self.fade.setAlphaScale(smooth((t-1.34)/.29))
            return
        self.outside()
        x,y=self.porch
        self.g['stream'](x,y)
        if self.first and t<=9.7:
            deadline=time.perf_counter()+.009
            for key in [(-1,1),(-1,2),(-2,1),(-2,2),(0,1),(0,2)]:
                if key not in self.g['loaded'] and not self.g['run_slice'](key,False,deadline):
                    if t>=9.6:
                        self.t=9.59
                        self.fade.setAlphaScale(1)
                        return
                    break
        # Match the east-facing exterior sash, then land on the walk.
        f=min(1,(t-1.65)/.76)
        a.x=x-1.18+2.54*f
        a.y=y-2.02
        a.facing=pi/2
        a.alt=1.16*(1-f)+2.06*f*(1-f)
        a.v=(.90-4.12*f)/.76 if f<1 else 0
        a.moving=False
        a.kitty.update(a,dt)
        if a.story and not a.welcome:a.mission.watch_window(dt)
        a.kitty.body.setP(-16*f*sin(pi*f))
        if f<.7:a.kitty.shadow.hide()
        a.kitty.body.setZ(a.kitty.body.getZ()-.064*sin(pi*smooth((t-2.41)/.24)))
        z=self.g['floor_height'](a.x,a.y)
        self.fade.setAlphaScale(1-smooth((t-1.65)/.23))
        if t<3.1:
            cam.setPos(x+5.45,-y+4.1,z+1.48)
            cam.lookAt(.65*a.x-.35*5.9,-.65*a.y+.35*15,z+.77+a.alt*.48)
        elif not self.first:
            self.finish()
            return
        elif t<9.6:
            u=smooth((t-3.1)/6.5)
            a.camLens.setNear(1.5)
            cam.setPos(x+13+34*u,-y+12+49*u,z+10+49*u)
            cam.lookAt(x-6*u,-y-48*u,z+1.5)
            self.caption('KNOXVILLE, IOWA','Every street looks different from down here.',
                         smooth((t-3.6)/.65)*smooth((9.35-t)/.65))
            self.fade.setAlphaScale(1-smooth((t-3.1)/.42)+smooth((t-9.18)/.42))
        elif t<14.6:
            u=smooth((t-9.6)/5)
            a.camLens.setNear(1.5)
            angle=.32+.68*u
            height=self.g['land'](-64.9,206.45)
            cam.setPos(-64.9+57*sin(angle),-206.45+57*cos(angle),height+48+13*u)
            cam.lookAt(-64.9,-206.45,height+26)
            self.caption('WATER WORKS','See that blue tower? It stands south of home.',
                         smooth((t-10)/.5)*smooth((14.35-t)/.5))
            self.fade.setAlphaScale(1-smooth((t-9.6)/.42)+smooth((t-14.18)/.42))
        elif t<20:
            a.camLens.setNear(self.near)
            u=smooth((t-14.6)/5.4)
            angle=pi/2+pi*.5*u
            from welcome import BIN
            target=atan2(BIN[0]-a.x,a.y-BIN[1])
            delta=target-pi/2
            a.facing=pi/2+atan2(sin(delta),cos(delta))*smooth((t-14.6)/1.2)
            a.kitty.body.setH(-a.facing*180/pi)
            d=1.7+1.9*u
            cam.setPos(a.x-d*sin(angle),-a.y-d*cos(angle),z+1.04+.74*u)
            cam.lookAt(a.x,-a.y,z+.43+.34*u)
            self.caption('HOME TURF','Someone was waiting for her.',
                         smooth((t-14.95)/.55)*smooth((19.8-t)/.7))
            self.fade.setAlphaScale(1-smooth((t-14.6)/.42))
        else:
            self.finish()
            return
        if self.first and 2.8<t<3.1:self.fade.setAlphaScale(smooth((t-2.8)/.3))
        a.sky.setPos(cam.getPos())

    def finish(self):
        self.a.voices.stop(self)
        self.outside()
        a=self.a
        x,y=self.porch
        a.x,a.y=x+1.36,y-2.02
        if self.g['blocked'](a.x,a.y) or not a.allowed(a.x,a.y):a.x,a.y=x,y
        a.safe_pos=(a.x,a.y)
        a.yaw=a.facing=pi
        a.pitch=-9
        a.alt=a.v=0.
        a.grounded=True
        a.moving=False
        a.kitty.body.setP(0)
        a.camLens.setNear(self.near)
        a.camLens.setFov(*self.view)
        self.overlay.removeNode()
        for n in (a.map,a.hud,a.health,a.help,a.meter.root):n.show()
        a.centered=False
        a.immunity=max(3.,a.immunity)
        a.keys.clear()
        a.crossing=None
        a.interaction_prompt.alpha=0.
        a.banner.current=a.score.zone(a.x,a.y)
        if self.first:a.seen_outside=True
        a.save_slot()
        a.advance(0,0)
