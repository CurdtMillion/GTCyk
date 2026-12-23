"""Startup cinematic for Knoxville's Panda3D world."""
from direct.gui.DirectGui import DirectFrame, DirectButton
from direct.gui.OnscreenText import OnscreenText
from panda3d.core import TextNode, TransparencyAttrib, Filename
from pathlib import Path
import math

class TitleIntro:
    def __init__(self, app):
        self.app=app; self.elapsed=0; self.menu=False
        self.root=DirectFrame(parent=app.aspect2d, frameColor=(0,0,0,0))
        self.root.setBin('fixed', 100)
        self.art=DirectFrame(parent=self.root, frameSize=(-1.78,1.78,-1,1), frameColor=(1,1,1,1), frameTexture=Filename.fromOsSpecific(str(Path(__file__).with_name('title_art.png').resolve())).getFullpath())
        self.portraits = {}
        for key, filename in [('whiskers','cat_big_whiskers.png'),('trash','raccoon_the_trashfather.png'),('pablo','cat_pablo_escopaw.png'),('fetch','dog_officer_fetch.png')]:
            texture = Filename.fromOsSpecific(str(Path(__file__).with_name(filename).resolve())).getFullpath()
            panel = DirectFrame(parent=self.root, frameSize=(-1.78,1.78,-1,1), frameColor=(1,1,1,1), frameTexture=texture)
            panel.hide()
            self.portraits[key] = panel
        self.shade=DirectFrame(parent=self.root,frameSize=(-2.5,2.5,-1,1),frameColor=(0,0,0,1))
        self.shade.setTransparency(TransparencyAttrib.MAlpha)
        self.caption=OnscreenText(parent=self.root,text='',pos=(0,-.72),scale=.065,fg=(1,.87,.62,1),shadow=(0,0,0,1),mayChange=True)
        self.skip=OnscreenText(parent=self.root,text='SPACE / ESC  •  SKIP',pos=(0,-.91),scale=.043,fg=(1,1,1,1),shadow=(0,0,0,1))
        self.buttons=[]
        self.hud=[app.hud,app.help,app.health,app.map,app.nearest]
        app.taskMgr.remove('walk')
        if app.captured:app.capture()
        self.music=app.loader.loadMusic(Filename.fromOsSpecific(str(Path(__file__).with_name('title_theme.ogg'))))
        self.music.setLoop(True);self.music.setVolume(.55);self.music.play()
        app.accept('space',self.show_menu);app.accept('escape',self.show_menu);app.accept('enter',self.show_menu)
        app.taskMgr.add(self.tick,'title-intro')
    def tick(self,task):
        if self.menu:return task.cont
        a=self.app;t=task.time;self.elapsed=t
        if t>=28:self.show_menu();return task.cont
        # Actual game-world streaming follows the cinematic camera.
        shots=[(0,0,42,0.4),(221,811,53,1.0),(-990,-34,60,2.2)]
        i=0 if t<7 else 1 if t<14 else 2
        x,y,h,angle=shots[i];u=t-(0,7,14)[i]
        a.x=x+u*3*math.cos(angle);a.y=y+u*3*math.sin(angle)
        a.fly=True;a.alt=h;a.yaw=angle+u*.055;a.pitch=-32;a.keys.clear();a.advance(.016)
        for node in self.hud:node.hide()
        for _,_,node in a.signs:node.hide()
        key = 'whiskers' if 4<=t<7 else 'trash' if 11<=t<14 else 'pablo' if 18<=t<21 else 'fetch' if 21<=t<24 else None
        self.art.hide()
        for panel in self.portraits.values():panel.hide()
        if key:
            panel=self.portraits[key];panel.show();panel.setScale(1+.025*math.sin(t*.6))
        elif t>=24:
            self.art.show();self.art.setScale(1+.025*math.sin(t*.6))
        self.caption.setText(['EVERY TOWN HAS SECRETS','DOWNTOWN / KNOXVILLE','THE RACEWAY'][i] if not key and t<24 else '')
        self.shade['frameColor']=(0,0,0,max(0,1-t/1.2,*(1-abs(t-cut)/.35 for cut in (4,7,11,14,18,21,24))))
        return task.cont
    def show_menu(self):
        if self.menu:return
        self.menu=True
        for panel in self.portraits.values():panel.hide()
        self.art.show();self.art.setScale(1);self.shade['frameColor']=(0,0,0,.12);self.caption.setText('');self.skip.hide()
        for label,z,cmd in [('START NEW GAME',-.48,self.start),('LOAD SAVED GAME',-.68,self.no_save)]:
            self.buttons.append(DirectButton(parent=self.root,text=label,text_scale=.058,text_fg=(1,.93,.77,1),frameColor=(.06,.08,.09,.94),frameSize=(-.57,.57,-.075,.075),pos=(-.83,0,z),relief=1,command=cmd))
        self.notice=OnscreenText(parent=self.root,text='',pos=(-.83,-.85),scale=.04,fg=(1,.85,.55,1),mayChange=True)
        self.app.accept('enter',self.start);self.app.accept('escape',self.app.userExit)
    def no_save(self):self.notice.setText('No save system implemented yet.')
    def start(self):
        a=self.app;a.taskMgr.remove('title-intro');self.music.stop();self.root.destroy();a.reset();a.keys.clear()
        for node in self.hud:node.show()
        a.accept('space',a.jump);a.accept('escape',a.close_or_exit);a.accept('enter',a.go)
        if not a.captured:a.capture()
        a.taskMgr.add(a.tick,'walk')
