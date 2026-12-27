"""On-demand, single-floor interior scenes for GTCyk."""
from dataclasses import dataclass
from math import hypot, sin, cos, atan2, degrees, radians


@dataclass(frozen=True)
class Passage:
    """Exterior offsets from entrance, absolute indoor points, heights in metres."""
    outside: tuple
    sill: tuple
    inside: tuple
    landing: tuple
    heights: tuple = (1.16,1.05)
    via: tuple = ()

    def outdoor(self,entrance):
        x,y=entrance
        return tuple((x+u,y+v) for u,v in (*self.via,self.outside,self.sill))


@dataclass(frozen=True)
class Interior:
    name: str
    entrance: tuple
    size: tuple = (8., 10.)
    spawn: tuple = (0., 3.5)
    exit: tuple = (0., 4.2)
    # x, y, width, depth, height, color
    fixtures: tuple = ()
    home: bool = False
    exit_label: str = "Exit building"
    passage: Passage | None = None


class InteriorManager:
    def __init__(self, app, build):
        self.app, self.build = app, build
        self.cards=None
        self.registry = {}
        self.solids=[];self.opening=0
        self.active = None
        self.root = None

    def register(self, key, definition):
        if key in self.registry:
            raise ValueError('Duplicate interior: '+key)
        self.registry[key] = definition

    def actions(self):
        a = self.app
        if self.active:
            if self.opening:return
            distance = hypot(self.x-self.active.exit[0], self.y-self.active.exit[1])
            if distance < 1.4 and a.grounded:
                yield distance, self.active.exit_label, self.request_exit
            return
        if not a.grounded or a.alt > .1 or a.ride or a.cover:
            return
        for definition in self.registry.values():
            distance = hypot(a.x-definition.entrance[0], a.y-definition.entrance[1])
            if distance < 2 and a.allowed(*definition.entrance):
                yield distance, 'Enter '+definition.name, lambda d=definition: self.request_entry(d)

    def request_entry(self,definition):
        if definition.passage and hasattr(self.app,'travel_passage'):
            self.app.travel_passage(definition,True)
        else:self.enter(definition)

    def request_exit(self):
        d=self.active
        if d.home and self.app.story and not self.app.seen_outside:
            self.app.exit_window()
        elif d.passage and hasattr(self.app,'travel_passage'):
            self.app.travel_passage(d,False)
        else:self.leave()

    def enter(self, definition, opening=False):
        a = self.app
        if self.active or a.fly or a.cover or a.ride or not a.grounded:
            return
        self.root = self.build(definition)
        keep = (self.root, a.camera, a.kitty.body, a.kitty.shadow)
        self.hidden = [n for n in a.render.getChildren() if n not in keep and not n.isHidden()]
        for n in self.hidden: n.hide()
        self.root.setFogOff(1)
        self.root.setColorScaleOff(1)
        self.saved_view = (a.yaw, a.pitch, a.facing, a.catview)
        self.active = definition
        self.solids=self.root.getPythonTag('room') or []
        self.opening=4.5 if opening else 0
        if opening and definition.home:
            if self.cards is None:self.cards=StoryCards(a)
            self.cards.show(0)
        self.x, self.y = definition.spawn if opening or not definition.home else (0,-3.45)
        a.map.hide()
        a.help.hide()
        a.clear_pose()
        a.yaw = a.facing = 0 if opening else radians(180)
        if opening:a.pose="sit"
        a.pitch = -12
        a.alt=self.top(self.x,self.y);a.v=0
        a.catview = False
        a.kitty.body.setFogOff(1)
        a.kitty.shadow.setFogOff(1)
        a.banner.root.hide()
        a.kitty.x, a.kitty.y = self.x, self.y
        for _, _, node in a.signs: node.hide()
        a.notice('Entered '+definition.name)
        self.advance(0)

    def leave(self):
        if not self.active: return
        a = self.app
        if self.active.home:
            a.x,a.y=self.active.entrance
            a.safe_pos=(a.x,a.y)
            a.immunity=max(a.immunity,3)
        a.map.show();a.help.show()
        self.opening=0;self.solids=[]
        if self.cards:self.cards.stop()
        self.root.removeNode()
        for n in self.hidden:
            if not n.isEmpty(): n.show()
        self.active = self.root = None
        a.yaw, a.pitch, a.facing, a.catview = self.saved_view
        a.alt = a.v = 0
        a.grounded = True
        a.clear_pose()
        a.kitty.body.clearFog()
        a.kitty.shadow.clearFog()
        a.kitty.x, a.kitty.y = a.x, a.y
        a.notice('Returned outdoors')

    def top(self,x,y,r=.12):
        return max((z for a,b,w,d,z in self.solids if abs(x-a)<w+r and abs(y-b)<d+r),default=.025)

    def clear(self, x, y, radius=.23):
        w, d = self.active.size
        if abs(x)>w/2-radius or abs(y)>d/2-radius: return False
        if self.top(x,y,radius)>self.app.alt+.035:return False
        return not any(abs(x-fx)<fw/2+radius and abs(y-fy)<fd/2+radius
                       for fx,fy,fw,fd,_,_ in self.active.fixtures)

    def advance(self, dt):
        a = self.app
        k = a.keys.__contains__
        if self.opening:
            k=lambda key:False
        pan, tilt = (0,0) if self.opening else a.pad.look
        a.yaw += (pan*(.65+1.95*abs(pan))+(k('arrow_right')-k('arrow_left'))*1.95)*dt
        a.pitch = max(-55,min(25,a.pitch+(tilt*60+(k('arrow_up')-k('arrow_down'))*68)*dt))
        u,v = k('d')-k('a'), k('w')-k('s')
        if not self.opening and not (u or v): u,v = a.pad.move
        if u or v or not a.grounded or k('control'): a.clear_pose()
        a.sneaking = bool(k('control') and a.grounded)
        a.call_time = max(0,a.call_time-dt)
        if a.pose=='groom':
            a.groom_time=max(0,a.groom_time-dt)
            if not a.groom_time: a.pose='sit'
        boost=a.stamina.sprint_time(dt,k('shift') and (u or v) and not a.sneaking)
        speed=2.4*(dt+1.4*boost)/max(1,hypot(u,v))*(.38 if a.sneaking else 1)
        dx=speed*(u*cos(a.yaw)+v*sin(a.yaw)); dy=speed*(u*sin(a.yaw)-v*cos(a.yaw))
        oldx,oldy=self.x,self.y
        if self.opening:
            self.opening=max(0,self.opening-dt)
            if not self.opening:a.clear_pose()
        steps=max(1,int(dt*90)+1,int(hypot(dx,dy)/.05)+1)
        for _ in range(steps):
            t=dt/steps
            if not a.grounded:
                a.v-=12*t
                a.alt+=a.v*t
            if a.alt>2.45:a.alt=2.45;a.v=min(0,a.v)
            if self.clear(self.x+dx/steps,self.y,.14): self.x+=dx/steps
            if self.clear(self.x,self.y+dy/steps,.14): self.y+=dy/steps
            z=self.top(self.x,self.y,.14)
            if a.alt<=z+.01 and a.v<=0:a.alt=z;a.v=0;a.grounded=True
            else:a.grounded=False
        a.moving=hypot(self.x-oldx,self.y-oldy)>1e-7
        if a.moving: a.facing=atan2(self.x-oldx,oldy-self.y)
        a.sprinting=a.moving and boost>0
        a.stamina.update(dt,boost if a.sprinting else 0,a.moving)
        a.meter.draw(a.stamina,a.sprinting,False)
        a.kitty.update(a,dt)
        x,y=self.x,self.y
        h=min(2.92,a.alt+.46)
        if self.opening:
            u=1-self.opening/4.5
            u=u*u*(3-2*u)
            angle=radians(180*(1-u))
            a.camera.setPos(x+1.68*sin(angle),-y-1.65*cos(angle),.66+.82*u)
            a.camera.lookAt(x,-y,.49)
        elif a.catview:
            a.camera.setPos(x,-y,h+.2)
            a.camera.setHpr(-degrees(a.yaw),a.pitch,0)
        else:
            a.camera.setPos(x,-y,min(h+.65,3.2))
            for step in range(1,48):
                d=step*.05
                cx=x-d*sin(a.yaw);cy=y+d*cos(a.yaw)
                z=min(3.16,h+d*sin(radians(-a.pitch+8)))
                if self.top(cx,cy,.055)>z-.06 or abs(cx)>self.active.size[0]/2-.25 or abs(cy)>self.active.size[1]/2-.25:break
                a.camera.setPos(cx,-cy,z)
            a.camera.lookAt(x,-y,h)
        a.hud.setText(' HOME TURF   /   '+self.active.name+'  ')
        choice=next(self.actions(),None)
        a.nearest.show()
        by_window=hypot(x-self.active.exit[0],y-self.active.exit[1])<1.4
        if self.cards:
            if by_window and self.cards.index is not None:self.cards.stop()
            self.cards.update(dt)
        telling=self.cards is not None and self.cards.index is not None
        if self.opening:hint='Space  /  A    Skip camera'
        elif telling:hint='Backspace  /  B    Dismiss story'
        elif choice or getattr(a,'resume_time',0):hint=''
        elif not self.active.home:hint='Return to the entrance to leave.'
        elif by_window:hint='Land beside the open window.'
        elif x>2:hint='Go through the kitchen doorway into the living room.'
        else:hint='Living room   /   Face the teal front door. Look left for the orange curtains.'
        a.nearest.setText('  '+hint+'  ' if hint else '')
        a.health.setText('')

# Timings use gameplay seconds. Reaching the window dismisses the sequence.
OPENING_CARDS=(
    ("HOME ALONE", "Your human left for work.\nYou got the whole bed back.", 4.6),
    ("WAIT A SECOND", "A breeze ruffles your whiskers.\nSomeone left a window open.", 4.8),
    ("JUST ONE LOOK", "A bird chirps outside.\nYou could take a peek.\nWhat could possibly go wrong?", 5.8),
    ("THE OPEN WINDOW", "In the living room, face the teal\nfront door. The open window is on\nyour left, between the orange curtains.", 7.0),
)

class StoryCards:
    def __init__(self,app):
        from direct.gui.DirectGui import DirectFrame
        from direct.gui.OnscreenText import OnscreenText
        from panda3d.core import TextNode, TransparencyAttrib, Filename
        from pathlib import Path
        self.app=app
        self.root=app.a2dTopLeft.attachNewNode('home story')
        self.root.setTransparency(TransparencyAttrib.MAlpha)
        self.root.setBin('fixed',70)
        self.panel=DirectFrame(parent=self.root,frameSize=(0,1.14,-.328,0),
                               frameColor=(.035,.044,.06,.91))
        self.bar=DirectFrame(parent=self.root,frameSize=(0,.013,-.328,0),
                             frameColor=(1,.66,.12,1))
        def label(y,size,color):
            return OnscreenText(parent=self.root,text='',pos=(.048,y),
                fg=color,scale=size,align=TextNode.ALeft,mayChange=True)
        self.heading=label(-.071,.049,(1,.72,.23,1))
        self.body=label(-.15,.052,(1,.97,.87,1))
        path=Path(__file__).with_name('story_ding.wav')
        self.ding=None
        if path.is_file():
            self.ding=app.loader.loadSfx(Filename.fromOsSpecific(str(path)))
            if self.ding:self.ding.setVolume(.32)
        self.stop()

    def stop(self):
        self.index=None
        self.root.hide()
        self.app.voices.stop(self)
        if self.ding:self.ding.stop()

    def show(self,index):
        title,text,_=OPENING_CARDS[index]
        self.index=index
        self.age=0.
        self.heading.setText(title)
        self.body.setText(text)
        self.body.setScale(min(.052,1.05/max(1,self.body.textNode.getWidth())))
        self.root.setAlphaScale(0)
        self.root.show()
        if self.ding:self.ding.play()
        clip=self.app.voices.play(self,'NARRATOR',text)
        self.duration=max(OPENING_CARDS[index][2],clip.length()+.38 if clip else 0)

    def update(self,dt):
        if self.index is None:return
        self.age+=dt
        duration=self.duration
        if self.age>=duration:
            if self.index+1==len(OPENING_CARDS):self.stop()
            else:self.show(self.index+1)
            return
        alpha=min(1,self.age/.24,(duration-self.age)/.34)
        alpha=alpha*alpha*(3-2*alpha)
        self.root.setAlphaScale(alpha)
        self.root.setPos(.055-.06*(1-alpha),0,-.175)
