"""Follow That Van. Surface coordinates are metres east and south."""
from math import atan2,hypot,sin,cos,ceil,pi
from types import SimpleNamespace
from direct.gui.OnscreenText import OnscreenText
from direct.gui.DirectGui import DirectFrame
from panda3d.core import TextNode
from casebook import Case,POLE,POST,CLUES,TASKS,ROUTE,pose
from van_lines import BW,YK,F,SCENES
import van_art

class Van:
    mission_vehicle=True
    held=spawn_route=None
    route=SimpleNamespace(stops=())
    d=0
    def __init__(self,job,index):
        self.job=job;self.i=index;self.speed=0;self.departing=False
        self.x,self.y,self.t=pose(index,0)
        self.node=van_art.vehicle(job.g,job.a.render)
        self.lamps=job.g['road_lights'](self.node)
        self.place()
    def place(self):
        self.job.g['vehicle_pose'](self.node,self.x,self.y,self.t)
    def step(self,dt,traffic,player):
        j=self.job
        if self.departing:
            self.speed=min(6,self.speed+dt*2)
            self.y+=self.speed*dt;self.place()
            if self.y>-15:j.retire()
            return
        goal={'first':4,'second':8}.get(j.c.phase,0)
        if self.i>=goal or j.wait>0 or j.lost>0:
            self.speed=0;return
        x,y=ROUTE[self.i+1];dx=x-self.x;dy=y-self.y
        d=hypot(dx,dy)
        self.t=atan2(dy,dx)
        self.speed=min(4.4,self.speed+dt*2.3)
        if any(0<(c.x-self.x)*cos(self.t)+(c.y-self.y)*sin(self.t)<5.2 and
               abs((c.x-self.x)*sin(self.t)-(c.y-self.y)*cos(self.t))<1.92
               for c in traffic.cars if c is not self):
            self.speed=0;return
        if any(hypot(px-self.x-2.6*cos(self.t),py-self.y-2.6*sin(self.t))<1.6 for px,py in traffic.pedestrians):
            self.speed=0;return
        step=min(d,dt*self.speed)
        self.x+=step*cos(self.t);self.y+=step*sin(self.t)
        if step>=d:
            self.i+=1;self.x,self.y=x,y
            if self.i==goal:self.speed=0
            elif self.i in (1,5):j.wait=1.4
        self.place()

class Page:
    def __init__(self,j,choice=False):
        self.j=j;self.choice=choice;a=j.a;a.crossing=self
        self.root=DirectFrame(parent=a.aspect2d,frameSize=(-.91,.91,-.69,.69),frameColor=(.05,.086,.105,.99))
        self.root.setBin('fixed',145)
        def label(x,y,t,size,color):
            OnscreenText(parent=self.root,text=t,pos=(x,y),scale=size,align=TextNode.ALeft,fg=color)
        gold=(1,.76,.33,1);cream=(1,.96,.85,1)
        label(-.79,.52,'05:45    /    ROCHE STREET' if choice else 'YK    /    FIELD NOTES      02',.069,gold)
        c=j.c
        if choice:
            rows=['The van makes its rounds at dawn.','Whiskers will meet me at the marked pole.','','E  /  X       Wait until dawn','Space  /  A       Come back later']
        else:
            rows=[(a.combat.hint() if c.phase=='ready' and not a.combat.collar else TASKS[c.phase]) if a.welcome==5 else 'The Missing Tag   /   Finish the trail first.',
                  'Finch   /   Brass tag. Bite mark. Wet green paint.' if a.welcome==5 else 'Finch   /   Missing.',
                  'White van   /   Mismatched doors. Green paw.' if c.reached('board') else 'Vehicle   /   Unconfirmed.',
                  'Bowl   /   The food was untouched.' if c.bowl else 'Bowl   /   No notes.',
                  'Paint   /   Fresh paw on the post.' if c.paint else 'Paint   /   No sample.',
                  'SC-017   /   Second Chances.' if c.phase=='done' else 'SC-017   /   Broken seal.' if c.reached('escape') else 'Seal   /   Unknown.',
                  'BW   /   Trust earned. Still hiding something.' if c.phase=='done' else 'BW   /   Lives in my yard. Claims it is his.',
                  'Fetch   /   Apparently garbage belongs to the law.' if c.reached('escape') else 'Watch   /   '+('Roof route confirmed.' if c.roof else 'No roof sighting.'),
                  'Next   /   Paws Off   -   story continues later.' if c.phase=='done' else 'Home Turf   /   Roche and Rock Island']
        for i,t in enumerate(rows):label(-.79,.345-i*.101,t,.046,cream)
        label(-.79,-.595,'FOLLOW THAT VAN' if choice else 'J  /  L-STICK  /  SPACE  /  A      CLOSE',.039,gold)
        a.voices.stop()
    def step(self,dt):pass
    def next_line(self):
        self.finish()
        if self.choice:self.j.begin()
    def finish(self):
        a=self.j.a;self.root.removeNode();a.crossing=None;a.action_keys={'e'};a.centered=False

class Shot:
    def __init__(self,j,key):
        self.j=j;self.key=key;a=j.a;a.crossing=self
        self.view=a.catview,a.moving,a.sprinting,a.sneaking
        a.catview=a.moving=a.sprinting=a.sneaking=False
        self.face=a.facing;self.a=a;self.hidden=[];self.age=self.t=0;self.index=-1
        for node in (a.hud,a.map,a.meter.root,a.help,a.health,a.nearest,a.prompt_label,a.banner.root,a.wanted.panel):
            if not node.isHidden():node.hide();self.hidden.append(node)
        a.street_life.hide();j.m.hide();a.voices.stop()
        for _,_,label in a.signs:label.hide()
        self.root=a.aspect2d.attachNewNode('Follow That Van');self.root.setBin('fixed',127)
        for lo,hi in [(.87,1),(-1,-.59)]:
            DirectFrame(parent=self.root,frameSize=(-5,5,lo,hi),frameColor=(.018,.03,.045,1))
        def label(z,size,color):
            return OnscreenText(parent=self.root,pos=(0,z),scale=size,fg=color,mayChange=True)
        self.name=label(-.686,.05,(1,.73,.29,1));self.sub=label(-.8,.06,(1,.97,.9,1))
        label(-.942,.035,(.7,.81,.86,1)).setText('E / X    NEXT         SPACE / A    SKIP')
        self.stage=a.render.attachNewNode('pickup')
        self.intro=3.8 if key in ('food','trap') else 0
        if self.intro:self.setup()
        else:self.next_line()
        if key=='law':
            from wanted import Unit
            self.fetch=Unit(a.wanted,True,0);self.fetch.node.reparentTo(self.stage)
            self.fetch.x=-94;self.fetch.y=-42;self.fetch.draw(-2,2,0)
        self.step(0)
    def setup(self):
        from neighborhood import Walker
        from wanted import build
        j=self.j;g=j.g;v=j.v
        self.driver=Walker(self.a.street_life,3);self.driver.node.reparentTo(self.stage)
        self.cat=g['Kitty'](tabby=self.key=='food')
        self.cat.body.reparentTo(self.stage)
        self.cat.shadow.reparentTo(self.stage);self.cat.mark.hide()
        self.bowl=build(g,self.stage,lambda m:g['round_shape'](0,0,[(0,.21),(.13,.29),(.14,.24),(.145,0)],'aebac2',12))
        self.food=build(g,self.stage,lambda m:g['round_shape'](0,0,[(.15,.22),(.21,0)],'ad7037',10))
        self.food.reparentTo(self.bowl)
        self.site=(-50,-101.5) if self.key=='food' else (-96,-44)
        self.st=SimpleNamespace(**vars(j.m.state))
    def next_line(self):
        if self.index>=0 and self.age<.22:return
        self.intro=0;self.index+=1;self.age=0
        if self.index>=len(SCENES[self.key]):self.finish();return
        who,text=SCENES[self.key][self.index]
        self.name.setText(who);self.sub.setText(text)
        self.sub.setScale(min(.06,1.84*self.a.getAspectRatio()/self.sub.textNode.getWidth()))
        clip=self.a.voices.play(self,who,text)
        self.duration=max(1.6,clip.length()+.38) if clip else max(2,len(text)*.062)
    def watch(self,x,y,dt):
        a=self.a
        if hypot(x-a.x,y-a.y)>.03:a.facing=atan2(x-a.x,a.y-y)
        a.kitty.update(a,dt)
    def stage_stop(self,dt):
        j=self.j;g=j.g;v=j.v;x,y=self.site;z=g['foot_level'](x,y)
        t=self.t if self.intro else 4+self.age
        self.watch(x,y,dt)
        food=self.key=='food'
        k=min(1,t/1.7)
        self.driver.node.setPos(x+.5,-y,z);self.driver.node.setH(-105);self.driver.node.setP(30*sin(min(1,t/1.6)*pi))
        self.bowl.setPos(x,-y,z+.05+max(0,1-t)*.8)
        if t>1:self.food.show()
        else:self.food.hide()
        s=self.st;s.x=x-2.8+2.32*k;s.y=y;s.facing=pi/2;s.alt=0;s.pose='';s.moving=k<1;s.ride=None
        self.cat.update(s,dt);self.cat.mark.hide()
        if food:self.cat.head.setP(-26*k)
        elif t>1.75:
            self.bowl.setZ(z+.05+min(1,t-1.75)*.8)
            if t>2.45:
                self.a.camera.setPos(self.a.x+2,-self.a.y+1,g['foot_level'](self.a.x,self.a.y)+self.a.alt+1.1)
                self.a.camera.lookAt(self.a.x,-self.a.y,g['foot_level'](self.a.x,self.a.y)+self.a.alt+.4)
                if not getattr(self,'latched',False):
                    self.latched=True
                    if j.latch:j.latch.play()
                    if self.a.calls:self.a.calls[0].play()
                return
        self.a.camera.setPos(x-2.45,-y+1.69,z+1.55)
        self.a.camera.lookAt(x,-y,z+.56)
    def step(self,dt):
        self.t+=dt;self.age+=dt
        if self.index<0:
            if self.t>=self.intro:self.next_line()
        elif self.age>=self.duration:
            self.next_line()
            if self.a.crossing is not self:return
        a=self.a;j=self.j;g=j.g;key=self.key
        if key in ('food','trap'):self.stage_stop(dt);return
        if key=='stake':
            v=j.v;x,y=v.x,v.y
            self.watch(x,y,dt)
            z=g['foot_level'](x,y)
            if self.index==3:
                a.camera.setPos(x-.72,-y-2.9,z+1.53)
                a.camera.lookAt(x-.44,-y-1.65,z+1.23)
            else:
                a.camera.setPos(x-3.55,-y+3.8+.28*sin(self.t),z+1.84)
                a.camera.lookAt(x,-y,z+1)
            return
        x,y={'practice':(-6.9,j.m.patrol.y),'gift':(-6.9,j.m.patrol.y),'offer':(-6.9,j.m.patrol.y),'home':POST,'law':(-94,-42),'seal':(-96,-40)}[key]
        saved=a.x,a.y,a.alt
        if key=='home':a.x,a.y,a.alt=-7.065,-17.59,0
        if key=='seal':a.x,a.y,a.alt=-96,-41.6,0
        # Leave headroom between actors even when interaction started at zero distance.
        if key in ('offer','gift','practice','home') and hypot(a.x-x,a.y-y)<1.32:
            y=a.y+1.42 if a.y<-12 else a.y-1.42
        if key=='law':
            j.m.pose(dt,-97,-41-min(5,self.t*2),mode='',walking=self.t<2.5,running=True,heading=0)
        else:j.m.pose(dt,x-(.85 if key=='seal' else 0),y)
        self.watch(x-(.85 if key=='seal' else 0),y,dt)
        speaker=SCENES[key][self.index][0]
        if speaker==YK:
            x,y=a.x,a.y
            z=g['foot_level'](x,y)+a.alt
            # Frame a three-quarter portrait along the actual eyeline.
            az=a.facing-.94
            a.camera.setPos(x+1.58*sin(az),-y+1.58*cos(az),z+.83)
        elif speaker==F:
            z=g['foot_level'](x,y)
            a.camera.setPos(x-1.59,-y-1.48,z+1.02)
        else:
            if key=='seal':x-=.85
            z=g['foot_level'](x,y)
            az=atan2(a.x-x,y-a.y)+.94
            a.camera.setPos(x+1.68*sin(az),-y+1.68*cos(az),z+.88+.04*sin(self.t))
        a.camera.lookAt(x,-y,z+(.62 if speaker!=YK else .45))
        a.x,a.y,a.alt=saved
    def finish(self):
        a=self.a;j=self.j
        a.voices.stop(self)
        a.facing=self.face
        a.catview,a.moving,a.sprinting,a.sneaking=self.view
        if self.key=='trap':
            if j.latch:j.latch.stop()
            if a.calls:a.calls[0].stop()
        if hasattr(self,'cat'):self.cat.mark.removeNode()
        self.stage.removeNode();self.root.removeNode()
        for node in self.hidden:node.show()
        a.crossing=None;a.centered=False;a.action_keys={'e'};a.keys.clear()
        a.immunity=max(a.immunity,3.)
        j.after(self.key)

class Follow:
    def __init__(self,a,g):
        self.a=a;self.g=g;self.c=Case()
        self.depart=None;self.v=self.props=None;self.pending=False
        self.wait=self.lost=0.;self.reward=0.
        from game_voice import ROOT,Filename
        path=ROOT/'van/latch.ogg'
        self.latch=a.loader.loadSfx(Filename.fromOsSpecific(str(path))) if path.exists() else None
    @property
    def m(self):return self.a.mission
    def active(self):return self.a.story and self.a.welcome==5 and self.a.seen_outside
    def journal(self):
        a=self.a
        if isinstance(a.crossing,Page) and not a.crossing.choice:a.crossing.finish()
        elif a.playing and not (a.crossing or a.directory or a.atlas is not None or a.gameover or a.resume_time):Page(self)
    def retire(self):
        if self.depart:
            if self.depart in self.a.traffic.cars:self.a.traffic.cars.remove(self.depart)
            self.depart.node.removeNode();self.depart=None
    def clean(self):
        self.retire()
        if self.v:
            if self.a.ride is self.v:self.a.ride=None;self.a.grounded=False
            if self.v in self.a.traffic.cars:self.a.traffic.cars.remove(self.v)
            self.v.node.removeNode();self.v=None
        if self.props:self.props.removeNode();self.props=None
    def load(self,data):
        self.clean();self.c=Case.restore(data);self.reward=0;self.pending=self.c.phase not in ('ready','done','dawn','return')
    def change(self,key):
        self.c.advance(key);self.a.save_slot()
    def begin(self):
        a=self.a
        if not 330<=a.minutes<=360:a.minutes=345
        a.last_sky=None
        self.change('dawn')
    def spawn(self,k):
        self.clean()
        if not self.a.traffic.enabled:self.a.traffic.toggle()
        self.v=Van(self,k);self.a.traffic.cars.append(self.v)
        self.lost=0.;self.wait=25 if not k else 10
    def target(self):
        p=self.c.phase
        if p=='ready':return -6.9,self.m.patrol.y
        if p=='dawn':return POLE
        if p in ('board','first','second') and self.v:return self.v.x,self.v.y
        if p=='search':return CLUES['seal']
        if p=='return':return POST
    def action(self):
        a=self.a;p=self.c.phase
        if not self.active() or a.interiors.active or a.ride or not a.grounded or a.alt>.5:return
        if p in ('ready','return'):
            d=hypot(a.x+6.9,a.y-(self.m.patrol.y if p=='ready' else POST[1]))
            if d<2.15 and not self.m.patrol.depart:
                if p=='ready' and not a.combat.collar:
                    if a.combat.step in (-1,5):
                        key='practice' if a.combat.step<0 else 'gift'
                        return d,'Claws Out' if key=='practice' else 'Accept the collar',lambda:Shot(self,key)
                    return d,'Practice   /   '+a.combat.hint(),lambda:a.notice(a.combat.hint())
                return d,'Follow That Van' if p=='ready' else 'Show Whiskers the seal',lambda:Shot(self,'offer' if p=='ready' else 'home')
        if p=='search':
            for key,(x,y) in CLUES.items():
                if key!='seal' and getattr(self.c,key):continue
                d=hypot(a.x-x,a.y-y)
                if d<2:return d,'Inspect '+key,lambda k=key:self.inspect(k)
        if self.v and self.wait>0 and p in ('board','second'):
            d=hypot(a.x-self.v.x,a.y-self.v.y)
            if d<4:return d,'Climb onto van',self.board
    def board(self):
        a=self.a;v=self.v
        if not v or v.speed:return
        a.clear_pose();a.x,a.y=v.x,v.y;a.ride=v;a.v=0;a.grounded=True;a.drift=(0.,0.)
        a.alt=self.g['car_deck'](v,v.x,v.y)-self.g['foot_level'](v.x,v.y)
        self.wait=min(self.wait,2.)
    def inspect(self,key):
        if key=='seal':Shot(self,'seal')
        else:
            setattr(self.c,key,True);self.a.save_slot()
            self.a.notice('Untouched food. Still warm.' if key=='bowl' else 'Fresh green paint on the post.')
    def pursue(self):
        a=self.a;w=a.wanted;w.grace=0.;a.immunity=4
        if w.alert.level<2:w.report('Department property',2-w.alert.level)
        w.alert.grab=w.alert.hidden=0
        # A patrol responds to the report. Fetch appears in the encounter,
        # then tracks with the team at the usual three-paw threshold.
    def after(self,key):
        a=self.a
        if key=='practice':a.combat.teach();return
        if key=='gift':a.combat.reward();return
        if key=='offer':Page(self,True)
        elif key=='stake':self.change('board')
        elif key=='food':
            self.wait=10;self.change('second')
        elif key=='trap':
            if a.ride is self.v:
                a.x,a.y=-96,-42;a.alt=0;a.v=0;a.ride=None;a.grounded=True
            self.v.departing=True
            self.depart=self.v;self.v=None
            self.props=van_art.evidence(self.g,a.render);self.change('search')
        elif key=='seal':Shot(self,'law')
        elif key=='law':
            self.clean();self.change('escape');self.pursue()
        elif key=='home':
            self.change('done');self.reward=10
            self.m.patrol.y=POST[1];self.m.patrol.goal=-24
    def retry(self):
        a=self.a;p=self.c.checkpoint()
        if p not in ('board','second','search','escape'):return
        self.c.phase=p;self.pending=False;self.lost=0;self.wait=0
        self.clean();a.reset();a.immunity=5;a.heal_delay=0.
        a.x,a.y={'board':POLE,'second':(-50,-102),'search':(-96,-42),'escape':(-96,-42)}[p]
        a.safe_pos=(a.x,a.y)
        if p in ('board','second'):self.spawn(0 if p=='board' else 4)
        elif p=='search':self.props=van_art.evidence(self.g,a.render)
        else:self.pursue()
        a.notice('Follow That Van   /   Checkpoint restored')
    def update(self,dt):
        a=self.a;m=self.m;p=self.c.phase
        if not self.active() or not m.available() or a.crossing or a.atlas is not None or a.directory or a.fly:return
        if self.pending:self.retry();return
        if p=='done':
            if self.reward>0:
                self.reward-=dt;m.prompt.setText('  MISSION PASSED   /   Follow That Van  \n  SC-017   +   Trust earned   /   J   Journal  ');m.prompt.show()
            return
        if p=='ready' and m.reward>0:return

        if p=='dawn' and hypot(a.x-POLE[0],a.y-POLE[1])<5 and a.grounded and not a.ride:
            a.minutes=345;a.last_sky=None;a.update_day(0)
            self.spawn(0);Shot(self,'stake');return
        if p in ('board','first','second'):
            v=self.v
            if not v or v not in a.traffic.cars:self.retry();return
            d=hypot(a.x-v.x,a.y-v.y)
            self.lost=self.lost+dt if d>55 else 0
            if self.lost>=15:self.retry();return
            if a.ride is v:
                self.c.roof=True
                if v.speed==0:self.wait=min(self.wait,2.)
            self.wait=max(0.,self.wait-dt)
            if p=='board' and not self.wait:self.change('first')
            if d<19 and (p=='first' and v.i==4 or p=='second' and v.i==8):
                Shot(self,'food' if p=='first' else 'trap');return
        if p=='escape' and not a.wanted.alert.level:self.change('return');p='return'
        if p=='return':
            m.patrol.y=m.patrol.goal=POST[1];m.patrol.depart=0
            m.pose(dt,*POST)
        target=self.target()
        m.pin.hide();m.mark.hide()
        msg=TASKS[p]
        if target:
            x,y=target
            dx=x-a.origin[0];dy=y-a.origin[1];scale=min(.00059,.253/max(1,abs(dx),abs(dy)))
            m.pin.setText('BW' if p in ('ready','return') else '*')
            m.pin.setPos(dx*scale,-dy*scale-.017);m.pin.show()
            if p in ('dawn','search','return','ready'):
                m.mark.setPos(x,-y,self.g['foot_level'](x,y)+.12);m.mark.show()
            msg+=f'   {round(hypot(a.x-x,a.y-y))} m'
        if self.lost:msg=f'Regain the van   /   {ceil(15-self.lost)} s'
        elif p in ('board','second') and self.wait>0:msg=f'Board or follow   /   Leaves in {ceil(self.wait)} s'
        elif p=='search':msg+='   /   Optional clues '+str(int(self.c.paint)+int(self.c.bowl))+'/2'
        if p=='ready' and not a.combat.collar:
            m.prompt.setText('  CLAWS OUT    /    P   Controls  \n  '+a.combat.hint()+'  ');m.prompt.show();return
        m.prompt.setText('  FOLLOW THAT VAN    /    J   Field notes  \n  '+msg+'  ');m.prompt.show()
