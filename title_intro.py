"""Grand Theft Catnip: Yellow Kitty -- cinematic startup V4.0 / Knoxville Noir."""
import math
import time
from pathlib import Path
from direct.gui.DirectGui import DirectFrame, DirectButton
from direct.gui.OnscreenText import OnscreenText
from panda3d.core import Filename, TransparencyAttrib, TextNode


class TitleIntro:
    def __init__(self, app):
        self.app = app
        # Access the running world's globals without importing Knoxville twice.
        self.world = app.advance.__func__.__globals__
        # Focal point, height above terrain, orbit radius, camera altitudes,
        # start/end bearing in degrees, horizontal field of view, caption.
        self.shots = [
            (0, 0, 2, 46, 48, 36, 149, 170, 68, 'EVERY TOWN HAS SECRETS'),
            (241.69, 761.68, 16, 86, 79, 64, 30, 66, 72, 'DOWNTOWN  /  COURTHOUSE SQUARE'),
            (-990, -131, 0, 187, 235, 202, 99, 77, 83, 'KNOXVILLE RACEWAY'),
            (-90, -48, 3, 41, 34, 27, 251, 280, 71, 'THE NEIGHBORHOOD'),
            (-65, 206, 19, 89, 94, 75, 311, 338, 64, 'THIS TOWN IS HERS')]
        self.original_near = app.camLens.getNear()
        self.original_fov = app.camLens.getFov()
        self.original_fog = app.haze.getExpDensity()
        self.queue = []
        self.prepared = None
        self.exit_at = None
        self.root = DirectFrame(parent=app.aspect2d, frameColor=(0,0,0,0))
        self.root.setBin('fixed', 100)
        self.stage = self.root.attachNewNode('print frame')
        self.backing = DirectFrame(parent=self.root, frameSize=(-6,6,-2,2),frameColor=(.045,.048,.06,1))
        self.backing.setBin('fixed',100)
        self.art = self.picture('title')
        self.portraits = [self.picture(n) for n in ('whiskers','trash','pablo','fetch')]
        self.locations = [self.layer(self.stage, 'scene'+str(i), 102) for i in range(len(self.shots))]
        self.bars = []
        for low,high in [(-1,-.88),(.88,1)]:
            bar=DirectFrame(parent=self.root,frameSize=(-6,6,low,high),frameColor=(.045,.048,.06,1))
            bar.setBin('fixed',101)
            self.bars.append(bar)
        self.shade = DirectFrame(parent=self.root, frameSize=(-4,4,-1,1), frameColor=(0,0,0,1))
        self.shade.setTransparency(TransparencyAttrib.MAlpha)
        self.shade.setBin('fixed', 103)
        self.font = None
        for path in (Path('C:/Windows/Fonts/impact.ttf'), Path('C:/Windows/Fonts/ariblk.ttf')):
            if path.exists():
                try:
                    self.font = app.loader.loadFont(self.path(path))
                    if self.font: break
                except Exception: pass
        font = {'font': self.font} if self.font else {}
        self.caption = OnscreenText(parent=self.root, text='', pos=(0,-.924), scale=.042, fg=(1,.86,.57,1), shadow=(0,0,0,1), mayChange=True, **font)
        self.caption.setBin('fixed',104)
        self.skip = OnscreenText(parent=self.stage,text='SPACE  /  ESC  /  A     SKIP',pos=(1.61,-.932),align=TextNode.ARight,scale=.037,fg=(1,1,1,1),shadow=(0,0,0,1))
        self.skip.setBin('fixed',104)
        self.hud = [app.hud,app.help,app.health,app.map,app.nearest]
        for node in self.hud: node.hide()
        for _,_,node in app.signs: node.hide()
        # Hide the gameplay overlay, including the sprint meter.
        self.overlay = app.a2dBottomLeft
        self.overlay.hide()
        app.taskMgr.remove('walk')
        if app.captured: app.capture()
        self.bindings = {'t':(app.switch_traffic,[]),'h':(app.traffic_mode,[]),'f3':(app.toggle_fps,[]),'f4':(app.wildlife.toggle,[]),'l':(app.light,[]),'shift-space':(app.jump,[]),'r':(app.reset,[]),'f':(app.toggle,[]),'tab':(app.capture,[]),'y':(app.cat_cam,[]),'b':(app.directory_toggle,[])}
        for key,step in [('arrow_down',1),('arrow_up',-1),('arrow_left',-10),('arrow_right',10)]: self.bindings[key]=(app.select,[step])
        for key,index in [('1',1),('2',2),('3',next(j for j,p in enumerate(app.stops) if p[2]=='Anytime Fitness')),('4',next(j for j,p in enumerate(app.stops) if p[2]==self.world['BANK']))]: self.bindings[key]=(app.travel,[index])
        for key in self.bindings: app.ignore(key)
        self.music = app.loader.loadMusic(self.path(Path(__file__).with_name('title_theme.ogg')))
        self.music.setLoop(True); self.music.setVolume(.55); self.music.play()
        self.index=0; self.phase='opening'; self.elapsed=0.; self.menu=False
        self.buttons=[]; self.last=None
        for key in ('space','escape','enter'): app.accept(key,self.show_menu)
        app.taskMgr.add(self.tick,'title-intro')

    @staticmethod
    def path(path):
        return Filename.fromOsSpecific(str(path.resolve())).getFullpath()

    def layer(self, parent, name, order):
        path = Path(__file__).with_name('noir') / (name+'.png')
        layer=DirectFrame(parent=parent, frameSize=(-16/9,16/9,-1,1),
                          frameColor=(1,1,1,1),frameTexture=self.path(path))
        layer.setTransparency(TransparencyAttrib.MAlpha)
        layer.setBin('fixed',order)
        layer.hide()
        return layer

    def picture(self,name):
        art=self.layer(self.stage,name,101)
        lettering=self.layer(self.stage,name+'_type',102)
        return art,lettering

    def display(self, panel=None):
        # Fit every printed element into a centred 16:9 safe frame.
        self.stage.setScale(min(1,self.app.getAspectRatio()*9/16))
        for art,lettering in [self.art]+self.portraits:
            art.hide()
            lettering.hide()
        for location in self.locations:location.hide()
        t=self.elapsed
        if panel is None:
            self.backing.hide()
            for bar in self.bars:bar.show()
            label=self.locations[self.index]
            label.show()
            label.setX(-1.98*(1-min(1,max(0,(t-.24)/.47)))**3)
            label.setAlphaScale(min(1,max(0,(4.65-t)/.34)))
            return
        self.backing.show()
        for bar in self.bars:bar.hide()
        art,lettering=panel
        art.show()
        lettering.show()
        art.setScale(1 if self.menu else 1+.032*min(1,t/4.))
        if self.menu:
            lettering.setScale(.79)
            lettering.setPos(-.32,0,.14)
            lettering.setAlphaScale(1)
        else:
            lettering.setScale(1)
            lead=0 if self.phase=='opening' else .15
            progress=min(1,max(0,(t-lead)/.56))
            direction=1 if panel in (self.portraits[1],self.portraits[3]) else -1
            lettering.setPos(direction*.43*(1-progress)**3,0,0)
            lettering.setAlphaScale(progress)

    def prepare(self, index):
        # The gameplay streamer prunes around the moving player. For the
        # intro, build a fixed footprint per shot and freeze it for the take.
        w = self.world
        x, y = self.shots[index][:2]
        if index != self.prepared:
            self.prepared = index
            size = w['TILE']
            radius = (195, 225, 390, 170, 230)[index]
            keys = {(i, j) for i in range(math.floor((x-radius)/size), math.floor((x+radius)/size)+1)
                    for j in range(math.floor((y-radius)/size), math.floor((y+radius)/size)+1)}
            for small, key in list(w['pending']):
                if not small and key not in keys:
                    w['cancel_job']((small, key))
            for key in list(w['loaded']):
                if key not in keys:
                    w['loaded'].pop(key).removeNode()
            self.queue = sorted(keys - w['loaded'].keys(),
                                key=lambda k: math.hypot((k[0]+.5)*size-x, (k[1]+.5)*size-y))
            self.total = len(self.queue)
        deadline = time.perf_counter() + .016
        while self.queue and time.perf_counter() < deadline:
            if not w['run_slice'](self.queue[0], False, deadline):
                break
            self.queue.pop(0)
        return not self.queue

    def camera(self, index, t, dt):
        a = self.app
        x,y,focus,r,h0,h1,b0,b1,fov,_ = self.shots[index]
        u = min(1., t/5.)
        u = u * (.6 + u * (1.2 - .8*u))
        angle = math.radians(b0 + (b1-b0)*u)
        cx, cy = x + r*math.cos(angle), y + r*math.sin(angle)
        base = self.world['land'](x,y)
        a.camLens.setFov(fov)
        a.camLens.setNear(6.0 if index == 2 else 1.5)
        a.haze.setExpDensity(.00145 if index == 2 else self.original_fog)
        a.camera.setPos(cx, -cy, base + h0 + (h1-h0)*u)
        a.camera.lookAt(x, -y, base + focus)
        a.sky.setPos(a.camera.getPos())
        a.kitty.body.hide()
        a.kitty.shadow.hide()
        a.traffic.update(x, y, dt, True)
        a.bankclock.update(x, y)

    def fade(self, alpha):
        self.shade.setAlphaScale(max(0, min(1, alpha)))

    def tick(self, task):
        if self.menu:
            return task.cont
        now = time.perf_counter()
        delta = 0 if self.last is None else max(0, now-self.last)
        self.last = now
        dt = min(.08, delta)
        self.elapsed += delta
        t = self.elapsed
        if self.phase in ('opening','portrait'):
            opening = self.phase == 'opening'
            target = 0 if opening else self.index+1
            self.display(self.art if opening else self.portraits[self.index])
            ready = self.prepare(target)
            self.camera(target, 0, dt)
            if opening:
                pct = 100 - round(100*len(self.queue)/max(1,self.total))
                self.caption.setText(f'KNOXVILLE, IOWA   /   {pct}%')
            else:
                self.caption.setText('')
            # Use real time. A slow machine can still skip the intro at any point.
            if self.exit_at is None and ready:
                self.exit_at = max(t+.35, 1.8 if opening else 4.)
            self.fade(max(0 if opening else 1-t/.32,
                          1-(self.exit_at-t)/.35 if self.exit_at else 0))
            if self.exit_at is not None and t >= self.exit_at:
                self.index = target
                self.phase = 'city'
                self.elapsed = 0
                self.exit_at = None
        elif self.phase == 'city':
            self.display()
            self.caption.setText('')
            self.camera(self.index, t, dt)
            self.fade(max(1-t/.38, (t-4.6)/.4))
            if t >= 5:
                self.phase = 'portrait' if self.index < 4 else 'title'
                self.elapsed = 0
        elif self.phase=='title':
            self.display(self.art);self.caption.setText('');self.fade(max(0,1-t/.8))
            if t>=3:self.show_menu()
        return task.cont

    def show_menu(self):
        if self.menu:return
        self.page='main';self.selection=0
        self.menu=True;self.display(self.art);self.fade(.12);self.caption.setText('');self.skip.hide()
        font={'text_font':self.font} if self.font else {}
        for index,z in enumerate((-.48,-.68)):
            label='';cmd=lambda i=index:self.choose(i)
            b=DirectButton(parent=self.stage,text=label,text_scale=.067,text_fg=(1,.93,.77,1),frameColor=(.045,.048,.06,.97),frameSize=(-.57,.57,-.075,.075),pos=(-.83,0,z),relief=1,command=cmd,**font)
            b.setBin('fixed',105);self.buttons.append(b)
        self.notice=OnscreenText(parent=self.stage,text='',pos=(-.83,-.85),scale=.04,fg=(1,.85,.55,1),mayChange=True)
        self.notice.setBin('fixed',106)
        self.app.accept('enter',lambda:self.choose(self.selection))
        self.app.accept('escape',self.back)
        for key in ('arrow_up','arrow_down'):self.app.accept(key,self.move)
        self.refresh()

    def refresh(self):
        labels={'main':('START NEW GAME','LOAD SAVED GAME'),
                'load':('LOAD STORY','LOAD FREE ROAM')}[self.page]
        for i,b in enumerate(self.buttons):
            b['text']=labels[i]
            b['text_fg']=(1,.74,.21,1) if i==self.selection else (1,.93,.77,1)
            b['frameColor']=(.17,.13,.08,.99) if i==self.selection else (.045,.048,.06,.97)
        existing=(self.app.save_dir/'story.json').exists()
        message='New Game backs up your current Story.' if existing else ''
        self.notice.setText('Esc / B   Back' if self.page=='load' else message)

    def move(self):
        self.selection=1-self.selection
        self.refresh()

    def back(self):
        if self.page=='main':return self.app.userExit()
        self.page='main';self.selection=0;self.refresh()

    def choose(self,i):
        if self.page=='load':return self.start('story' if i==0 else 'roam')
        if i==0:return self.start('new')
        self.page='load'
        self.selection=0
        self.refresh()

    def start(self,mode='new'):
        import shutil
        from uuid import uuid4
        if not self.menu or not self.app.taskMgr.hasTaskNamed('title-intro'):return
        a=self.app
        a.story=mode!='roam'
        new=mode=='new'
        if new and a.slot().exists():
            try:shutil.copy2(a.slot(),a.save_dir/('story-backup-'+uuid4().hex+'.json'))
            except OSError:
                self.notice.setText('Backup failed. Story unchanged.')
                return
        a.load_slot(new=new)
        if not new and (a.fresh_home or not a.can_save):
            self.notice.setText('No readable save for this mode. Esc / B   Back')
            return
        a.taskMgr.remove('title-intro');self.music.stop();self.root.destroy()
        a.camLens.setFov(*self.original_fov)
        a.camLens.setNear(self.original_near)
        a.haze.setExpDensity(self.original_fog)
        a.kitty.shadow.show()
        a.keys.clear();a.kitty.body.show();self.overlay.show()
        for node in self.hud:node.show()
        for key,(fn,args) in self.bindings.items():a.accept(key,fn,args)
        a.accept('space',a.jump);a.accept('escape',a.close_or_exit);a.accept('enter',a.go)
        if not a.captured:a.capture()
        a.playing=True
        if new:
            a.interiors.enter(a.interiors.registry['yk_home'],opening=True)
            a.save_slot()
        else:a.begin_resume()
        a.taskMgr.add(a.tick,'walk')
