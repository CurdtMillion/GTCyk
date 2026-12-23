"""Grand Theft Catnip: Yellow Kitty -- cinematic startup V3.2."""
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
        self.original_fov = app.camLens.getFov()
        self.original_fog = app.haze.getExpDensity()
        self.queue = []
        self.prepared = None
        self.exit_at = None
        self.root = DirectFrame(parent=app.aspect2d, frameColor=(0,0,0,0))
        self.root.setBin('fixed', 100)
        self.art = self.picture('title_art.png')
        self.portraits = [self.picture(f) for f in ('cat_big_whiskers.png', 'raccoon_the_trashfather.png', 'cat_pablo_escopaw.png', 'dog_officer_fetch.png')]
        self.shade = DirectFrame(parent=self.root, frameSize=(-4,4,-1,1), frameColor=(0,0,0,1))
        self.shade.setTransparency(TransparencyAttrib.MAlpha)
        self.shade.setBin('fixed', 102)
        self.font = None
        for path in (Path('C:/Windows/Fonts/impact.ttf'), Path('C:/Windows/Fonts/ariblk.ttf')):
            if path.exists():
                try:
                    self.font = app.loader.loadFont(self.path(path))
                    if self.font: break
                except Exception: pass
        font = {'font': self.font} if self.font else {}
        self.caption = OnscreenText(parent=self.root, text='', pos=(0,-.73), scale=.085, fg=(1,.86,.57,1), shadow=(0,0,0,1), mayChange=True, **font)
        self.caption.setBin('fixed',103)
        self.skip = OnscreenText(parent=self.root,text='SPACE / ESC  -  SKIP',pos=(0,-.94),scale=.043,fg=(1,1,1,1),shadow=(0,0,0,1))
        self.skip.setBin('fixed',103)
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

    def picture(self, filename):
        panel=DirectFrame(parent=self.root,frameSize=(-16/9,16/9,-1,1),frameColor=(1,1,1,1),frameTexture=self.path(Path(__file__).with_name(filename)))
        panel.setBin('fixed',101); panel.hide(); return panel

    def display(self, panel=None):
        for p in [self.art]+self.portraits: p.hide()
        if panel is not None:
            panel.setScale(max(1,self.app.getAspectRatio()/(16/9)))
            panel.show()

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
            if self.exit_at is None and (ready or t >= 10):
                self.exit_at = max(t+.35, .85 if opening else 4.)
            self.fade(max(0 if opening else 1-t/.32,
                          1-(self.exit_at-t)/.35 if self.exit_at else 0))
            if self.exit_at is not None and t >= self.exit_at:
                self.index = target
                self.phase = 'city'
                self.elapsed = 0
                self.exit_at = None
        elif self.phase == 'city':
            self.display()
            self.caption.setText(self.shots[self.index][-1])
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
        self.menu=True;self.display(self.art);self.fade(.12);self.caption.setText('');self.skip.hide()
        font={'text_font':self.font} if self.font else {}
        for label,z,cmd in [('START NEW GAME',-.48,self.start),('LOAD SAVED GAME',-.68,self.no_save)]:
            b=DirectButton(parent=self.root,text=label,text_scale=.067,text_fg=(1,.93,.77,1),frameColor=(.06,.08,.09,.94),frameSize=(-.57,.57,-.075,.075),pos=(-.83,0,z),relief=1,command=cmd,**font)
            b.setBin('fixed',104);self.buttons.append(b)
        self.notice=OnscreenText(parent=self.root,text='',pos=(-.83,-.85),scale=.04,fg=(1,.85,.55,1),mayChange=True)
        self.notice.setBin('fixed',104)
        self.app.accept('enter',self.start);self.app.accept('escape',self.app.userExit)

    def no_save(self):self.notice.setText('No save system implemented yet.')

    def start(self):
        a=self.app;a.taskMgr.remove('title-intro');self.music.stop();self.root.destroy()
        a.camLens.setFov(*self.original_fov)
        a.haze.setExpDensity(self.original_fog)
        a.kitty.shadow.show()
        a.reset();a.keys.clear();a.kitty.body.show();self.overlay.show()
        for node in self.hud:node.show()
        for key,(fn,args) in self.bindings.items():a.accept(key,fn,args)
        a.accept('space',a.jump);a.accept('escape',a.close_or_exit);a.accept('enter',a.go)
        if not a.captured:a.capture()
        a.taskMgr.add(a.tick,'walk')
