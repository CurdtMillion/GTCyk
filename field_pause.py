"""In-game reference. The development page can be removed independently."""
from direct.gui.DirectGui import DirectFrame
from direct.gui.OnscreenText import OnscreenText
from panda3d.core import TextNode
GOLD=(1,.73,.28,1)
MINT=(.48,.87,.79,1)
WHITE=(.95,.96,.93,1)
PAGES=[
('Controls',[
('Walk / look','WASD / mouse','LS / RS'),
('Run / sneak','Shift / Ctrl','RT / LT'),
('Jump or climb','Space (hold)','A (hold)'),
('Interact / next','E','X'),
('Skip scene','Space','A'),
('Sit / groom / meow','C / G / Q','B / LB / RB'),
('View / free cursor','Y / Tab','Y / -'),
('Journal / music','J / U','LS / RS clicks'),
('Map / zoom','M / Z','View / X'),
('Destinations','B','LB + Menu'),
('Select / visit','Arrows / Enter','D-pad / A'),
('Dismiss chatter','Backspace','B')]),
('Claws out',[
('Swipe','Left click','LB + X'),
('Bite','Right click','LB + Y'),
('Dodge','V + direction','LB + B'),
('Hiss','K','LB + RB'),
('Pounce','Air + left click','Air + LB + X'),
('Combo','3 quick swipes','3 quick swipes'),
('Ambush','Pounce from height','Land by target'),
('Break a grab','Dodge or stun','Watch the warning'),
('Gear','Leather collar','25% less damage'),
('Practice','After the tag','Talk to Whiskers'),
('Hold LB first','Release alone','to groom')]),
('Dev tools',[
('FPS / wildlife','F3 / F4','-'),
('Story / free roam','F6','D-pad left'),
('Advance chapter','F7','D-pad right'),
('Erase story save','F8 twice','CAUTION'),
('Home preview','F9','-'),
('Add / clear alert','F10 / F11','-'),
('Traffic / hazards','T / H','-'),
('Fly / altitude','F / E or Q','Up / RB or LB'),
('Cycle daylight','L','D-pad down'),
('Return to spawn','R','-'),
('Raceway / square','1 / 2','-'),
('Gym / bank','3 / 4','-')]),
('Graphics',[]),('Exit',[])]
class Pause:
    def __init__(self,a,dev):
        self.a=a
        self.pages=[p for p in PAGES if dev or p[0]!='Dev tools']
        self.open=False
        self.root=None
    def toggle(self):
        a=self.a
        if not a.playing:return
        self.open=not self.open
        a.centered=False
        a.keys.clear()
        a.pad_groom=False
        if self.open:
            a.aspect2d.hide()
            self.i=0;self.pick=a.visuals.level
            self.clip=a.voices.current
            if self.clip and self.clip.status()==self.clip.PLAYING:
                self.offset=self.clip.getTime()
                self.clip.stop()
            else:self.clip=None
            self.draw()
        else:
            self.root.removeNode()
            self.root=None
            a.aspect2d.show()
            if self.clip:
                self.clip.setTime(self.offset)
                self.clip.play()
    def key(self,k):
        if k in ('escape','p'):self.toggle()
        elif k in ('arrow_left','arrow_right','tab'):
            self.i=(self.i+(-1 if k=='arrow_left' else 1))%len(self.pages)
            self.draw()
        elif self.pages[self.i][0]=='Graphics' and k in ('arrow_up','arrow_down','enter'):
            if k=='enter':
                self.a.visuals.apply(self.pick)
                self.pick=self.a.visuals.level
            else:self.pick=(self.pick+(1 if k=='arrow_down' else -1))%4
            self.draw()
        elif k=='enter':
            if self.i==len(self.pages)-1:self.a.userExit()
            else:self.toggle()
    def draw(self):
        if self.root:self.root.removeNode()
        r=self.root=self.a.render2d.attachNewNode('Paused')
        r.setScale(self.a.aspect2d.getScale()*min(1,self.a.getAspectRatio()/1.32))
        def box(l,h,b,t,c,n):
            f=DirectFrame(parent=r,frameSize=(l,h,b,t),frameColor=c)
            f.setBin('fixed',n)
        def label(x,y,s,size=.045,c=WHITE):
            t=OnscreenText(parent=r,text=s,pos=(x,y),scale=size,fg=c,align=TextNode.ALeft)
            t.setBin('fixed',205)
        box(-8,8,-8,8,(.009,.017,.025,.83),200)
        box(-1.27,1.27,-.9,.9,(.036,.071,.094,.99),201)
        box(-1.27,-1.25,-.9,.9,GOLD,202)
        label(-1.15,.73,'PAUSED',.103,GOLD)
        label(.34,.75,'KNOXVILLE   /   IOWA',.05,MINT)
        for j,(title,_) in enumerate(self.pages):
            label(-1.14+.48*j,.565,title.upper(),.044,GOLD if j==self.i else WHITE)
        _,rows=self.pages[self.i]
        if self.pages[self.i][0]=='Graphics':
            from city_visuals import NAMES
            v=self.a.visuals
            label(-1.14,.38,'QUALITY    /    '+NAMES[v.level].upper()+' ACTIVE',.044,MINT)
            for i,(name,desc) in enumerate(zip(NAMES,[
                    'Classic colors, no sun shadows',
                    'Street textures and foliage',
                    'Sun shadows, 1024 px',
                    'Longer shadows, 2048 px detail'])):
                y=.22-.155*i
                if i==self.pick:box(-1.17,1.16,y-.04,y+.088,(.09,.19,.21,1),203)
                label(-1.1,y,name,.056,GOLD if i==self.pick else WHITE)
                label(-.58,y,desc,.046)
            label(-1.12,-.41,'UP / DOWN    Choose          ENTER / A    Apply',.045,GOLD)
            label(-1.12,-.54,'Edge smoothing requests    Off   /   2x   /   4x   /   8x',.042,MINT)
            label(-1.12,-.64,v.status or 'Restart for sample changes. GPU support varies.',.038)
        elif rows:
            for j,row in enumerate([('ACTION','KEYBOARD','XBOX')]+rows):
                y=.43-j*.091
                if j%2:box(-1.19,1.19,y-.025,y+.057,(.064,.112,.14,1),203)
                for x,s in zip((-1.14,-.32,.45),row):label(x,y,s,.043,MINT if not j else WHITE)
        else:
            label(-1.12,.18,'Leave Knoxville?',.08)
            label(-1.12,0,'Enter / A    Save at the usual checkpoint and quit.',.05)
            label(-1.12,-.16,'Esc / B    Return to play.',.05,MINT)
        label(-1.14,-.825,'LEFT / RIGHT    Change page                         ESC / MENU    Resume',.041,GOLD)
