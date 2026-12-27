"""Chapter one, mission one. Coordinates are local metres east and south."""
from math import atan2, cos, hypot, pi, sin
from pathlib import Path
from types import SimpleNamespace
from panda3d.core import Filename, LineSegs, TextNode
from direct.gui.OnscreenText import OnscreenText
from direct.gui.DirectGui import DirectFrame

BIN=(-5.9,-15.)
POST=(-6.9,-15.65)
# Existing utility pole on Roche just north of Baker, then west toward Kent.
POLE=(-4.8625,-115.6375)
TREE=(-166,-116)
TARGETS=(POST,(POLE[0]-1.55,POLE[1]),TREE,TREE,POST,None)
TASKS=('Meet Big Whiskers','Inspect the green paw on North Roche',
       'Follow the scratches west to the tree','Recover the brass tag','Bring the tag to Big Whiskers','')
HINTS=('','Cross W Baker on N Roche. Inspect the marked pole.  E / X',
       'Follow W Baker toward N Kent. Climb the marked tree.  E / X','On the branch, take the tag.  E / X',
       'Find him by the green bin at home.','')
BW='BIG WHISKERS'
YK='YELLOW KITTY'
INTRO=[
 (BW,"Back through the window, Princess. This yard is closed.",'angry'),
 (YK,"It's my yard. You're sitting on our garbage.",'annoyed_1'),
 (BW,"Wait. You sleep in that window? Did a gray tom come by last night?",'suspicious'),
 (YK,"With a brass tag? He tapped on the glass. I thought he wanted in.",'curious_1'),
 (BW,"That's my brother, Finch. He was supposed to meet me here at dawn.",'neutral'),
 (YK,"He headed north. I saw him stop at the pole with the green paw.",'neutral_2'),
 (BW,"A green paw meant somebody left a bowl out for strays.",'neutral'),
 (BW,"Last week two cats followed those marks. Neither one came home.",'suspicious'),
 (YK,"And you're still here? Come on. Let's go find him.",'curious_2'),
 (BW,"The dog up on Roche chased me back here twice. He knows my scent.",'angry'),
 (YK,"He likes me. My human slips him bacon through the fence.",'happy_1'),
 (BW,"Look for three scratches on the pole. That's how Finch shows me which way he went.",'neutral'),
 (YK,"I'll check the pole. Can you watch the street in case he comes back?",'curious_1'),
 (BW,"I'll patrol Roche. Find me by the bin if you pick up his trail.",'neutral')]
RETURN=[
 (YK,"His marks pointed west. I found this caught in a tree.",'neutral_1'),
 (BW,"Let me see the edge. Is there a little bite out of it?",'suspicious'),
 (YK,"Yeah. Right by the hole for the ring.",'neutral_2'),
 (BW,"That was me. We were kittens. I thought it was a treat.",'neutral'),
 (YK,"You tried to eat your brother's name tag?",'curious_2'),
 (BW,"He could've had a new one. He wore this one for six years.",'neutral'),
 (YK,"Whiskers... there's something stuck to the back.",'curious_1'),
 (BW,"Green paint. Still tacky. That mark on the pole must be fresh.",'suspicious'),
 (YK,"Whoever paints those paws has to come back to leave the food.",'curious_2'),
 (BW,"A white van stops at that pole every dawn. I always figured it was the paper.",'neutral'),
 (YK,"Tomorrow, I'll get on the roof of that van. See where it takes me.",'happy_2'),
 (BW,"Tomorrow. For now, sit a spell. I'll take the first watch.",'neutral'),
 (YK,"I thought the yard was closed.",'happy_1'),
 (BW,"I'm making one exception.",'neutral')]
FOLLOW=[(BW,"When that van comes back, we follow it. Together.",'neutral')]
GOLD=(1,.75,.19,1)
def ease(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)

class Welcome:
    def __init__(self,a,g):
        self.a,self.g=a,g
        from neighborhood import Patrol
        self.patrol=Patrol(self)
        self.actor=g['Kitty'](tabby=True)
        self.state=SimpleNamespace(interiors=SimpleNamespace(active=False),fly=False,catview=False,
          cover=None,sprinting=False,v=0,ride=None,moving=False,sneaking=False,groom_time=0,call_time=0)
        self.time=self.reward=0
        self.prompt=OnscreenText(parent=a.a2dTopLeft,pos=(.053,-.251),scale=.041,
            align=TextNode.ALeft,fg=(1,.95,.8,1),bg=(.04,.055,.08,.9),mayChange=True)
        self.pin=OnscreenText(parent=a.map,text='*',scale=.065,fg=GOLD,shadow=(0,0,0,1))
        self.pin.setBin('fixed',7)
        lines=LineSegs();lines.setColor(*GOLD);lines.setThickness(4)
        for j in range(33):
            u=j*pi/16
            (lines.moveTo if j==0 else lines.drawTo)(.73*cos(u),.73*sin(u),.05)
        for side in (-1,1):
            lines.moveTo(side*.24,0,1.65);lines.drawTo(0,0,1.39)
        self.mark=a.render.attachNewNode(lines.create());self.mark.setColorScaleOff(1)
        self.sounds={}
        self.recent={BW:[],YK:[]}
        extras=[(who,'',f'corner_{i}') for who in (BW,YK) for i in range(4)]
        for actor,_,clip in INTRO+RETURN+FOLLOW+extras:
            if (actor,clip) in self.sounds:continue
            file=Path(__file__).parent/'assets'/'audio'/'animals'/('yk' if actor==YK else 'big_whiskers')/(clip+'.wav')
            if file.is_file():
                sound=a.loader.loadSfx(Filename.fromOsSpecific(str(file.resolve())))
                if sound:sound.setVolume(.62);self.sounds[actor,clip]=sound
        # The identifying scratches are just above the ground on the street-facing side.
        lines=LineSegs();lines.setThickness(3)
        for j in range(3):
            lines.setColor(1,.81,.43,1)
            lines.moveTo(-.14,-.05+j*.047,.44)
            lines.drawTo(-.14,-.09+j*.047,.66)
        lines.setColor(.32,1,.43,1);lines.setThickness(6)
        for y,z in [(0,.3),(-.055,.36),(0,.38),(.055,.36)]:
            lines.moveTo(-.145,y,z);lines.drawTo(-.145,y,z+.022)
        # The three scratches point west.
        lines.setColor(1,.8,.3,1)
        lines.moveTo(-.15,0,.49);lines.drawTo(-.72,0,.49)
        for dz in (-.14,.14):
            lines.moveTo(-.51,0,.49+dz);lines.drawTo(-.72,0,.49)
        self.clue=a.render.attachNewNode(lines.create())
        self.clue.setPos(POLE[0],-POLE[1],g['land'](*POLE))
        tag=LineSegs();tag.setThickness(5);tag.setColor(*GOLD)
        for i in range(17):
            t=i*pi/8
            r=.083 if i==3 else .15
            (tag.moveTo if not i else tag.drawTo)(0,r*cos(t),r*sin(t))
        tag.moveTo(0,0,.15);tag.drawTo(0,0,.34)
        tag.setColor(.25,.9,.35,1)
        tag.moveTo(0,-.06,0);tag.drawTo(0,.06,0)
        self.tag=a.render.attachNewNode(tag.create());self.tag.setColorScaleOff(1)
        h=next(h for x,y,h,_ in g['tree_shapes'](g['cell'](*TREE)) if (x,y)==TREE)
        self.tag.setPos(TREE[0]+.31,-TREE[1],g['land'](*TREE)+.37*h-.45)
        self.hide()
    def watch_window(self,dt):
        self.pose(dt,*BIN,1.)
    def available(self):
        a=self.a
        return a.story and a.seen_outside and not a.interiors.active and not a.gameover
    def target(self):
        return TARGETS[self.a.welcome]
    def hide(self):
        for n in (self.actor.body,self.actor.shadow,self.mark,self.clue,self.tag,self.pin,self.prompt):n.hide()
    def pose(self,dt,x,y,height=0,mode='sit',walking=False,heading=None,running=False):
        a=self.a;s=self.state
        s.x,s.y,s.alt,s.pose,s.moving=x,y,height,mode,walking
        s.sprinting=running
        s.facing=atan2(a.x-x,y-a.y) if heading is None else heading
        self.actor.update(s,dt)
        if height>.1:self.actor.shadow.hide()
        self.actor.mark.hide()
        self.actor.head.setR(3*sin(self.actor.t*1.3))
    def action(self):
        a=self.a
        if self.available() and a.welcome in (2,3) and a.tree and a.tree[:2]==TREE and a.alt>=a.tree[-1]:
            return 0,"Take Finch's tag",lambda:self.progress(4)
        if not self.available() or not a.grounded or a.alt>.45 or a.ride:return
        d=hypot(a.x-POST[0],a.y-self.patrol.y)
        if a.welcome in (1,2,3,5) and d<1.9 and not self.patrol.depart:
            if hypot(a.x+8.425,a.y+15.57)<min(d,.95):return
            return d,'Talk to Big Whiskers',self.patrol.chat_here
        if d<2.15 and a.welcome in (0,4) and self.patrol.y==POST[1]:
            return d,'Talk to Big Whiskers',self.talk
        if a.welcome==1:
            d=hypot(a.x-POLE[0],a.y-POLE[1])
            if d<2.6:return d,'Read the scratches',lambda:self.progress(2)
    def talk(self):
        a=self.a
        if a.crossing:return
        lines=INTRO if not a.welcome else RETURN if a.welcome==4 else FOLLOW
        a.crossing=Dialogue(self,lines)
    def progress(self,i):
        a=self.a;a.welcome=i
        if i in (1,5):self.patrol.depart_home()
        if i==2:a.notice('Three scratches point west along Baker toward Kent.')
        if i==4:
            self.tag.hide()
            a.notice("Finch's tag! The ring is broken.")
        if i==5:self.reward=9.
        a.save_slot()
    def update(self,dt):
        a=self.a
        if not self.available() or a.crossing or a.directory or a.atlas is not None:
            self.hide();return
        if self.time==0 and a.welcome in (1,2,3,5):
            self.patrol.y=-24.
            self.patrol.goal=-34.
            self.patrol.speed=1.9
        self.time+=dt
        d=hypot(a.x-POST[0],a.y-POST[1])
        if a.welcome:self.patrol.tick(dt)
        elif d<75:self.pose(dt,*BIN,1.)
        else:self.actor.body.hide();self.actor.shadow.hide()
        if a.welcome in (1,2,3) and hypot(a.x-POLE[0],a.y-POLE[1])<72:self.clue.show()
        else:self.clue.hide()
        if a.welcome in (2,3) and hypot(a.x-TREE[0],a.y-TREE[1])<32:
            self.tag.show();self.tag.setH(35*sin(2*self.time))
        else:self.tag.hide()
        if not a.welcome and d<3.7 and a.grounded and not (a.ride or a.cover or a.fly or a.catview) and a.alt<.4:
            self.talk();return
        if a.welcome in (2,3):
            perched=a.tree and a.tree[:2]==TREE and a.alt>=a.tree[-1]
            a.welcome=3 if perched else 2
        target=self.target()
        if not target:
            self.pin.hide();self.mark.hide()
            self.reward=max(0,self.reward-dt)
            if self.reward:
                self.prompt.setText('  MISSION COMPLETE  /  The Missing Tag  \n  Rest unlocked  /  Sit to heal 3x faster  ');self.prompt.show()
            else:self.prompt.hide()
            return
        x,y=target
        dx=x-a.origin[0];dy=y-a.origin[1]
        scale=min(.00059,.253/max(1,abs(dx),abs(dy)))
        self.pin.setPos(dx*scale,-dy*scale-.017);self.pin.show()
        z=self.g['foot_level'](x,y)
        self.mark.setPos(x,-y,z+.035+.025*sin(self.time*4))
        self.mark.setH(a.camera.getH());self.mark.show()
        distance=hypot(x-a.x,y-a.y)
        msg=f'  THE MISSING TAG   /   {round(distance)} m  \n  '+TASKS[a.welcome]+'  '
        if HINTS[a.welcome]:msg+='\n  '+HINTS[a.welcome]+'  '
        if a.welcome==4 and a.tree:msg="  FINCH'S TAG RECOVERED  \n  Jump down   Space / A   and head home.  "
        if self.prompt.getText()!=msg:self.prompt.setText(msg)
        self.prompt.show()

class Dialogue:
    def __init__(self,mission,lines):
        self.m=mission;self.a=a=mission.a;self.lines=lines
        self.t=self.age=0.;self.index=-1;self.sound=None
        self.hidden=[n for n in (a.hud,a.map,a.meter.root,a.help,a.health,a.nearest,a.prompt_label,a.banner.root) if not n.isHidden()]
        for n in self.hidden:n.hide()
        for _,_,n in a.signs:n.hide()
        a.street_life.hide()
        mission.hide()
        self.view=(a.yaw,a.pitch,a.facing,a.catview)
        a.catview=False;a.moving=False;a.clear_pose();a.sneaking=False
        self.root=a.aspect2d.attachNewNode('dialogue');self.root.setBin('fixed',120)
        self.bars=[DirectFrame(parent=self.root,frameSize=(-5,5,b,t),frameColor=(.03,.036,.05,.98))
                   for b,t in [(.86,1),(-1,-.59)]]
        self.name=OnscreenText(parent=self.root,pos=(0,-.685),scale=.052,fg=GOLD,mayChange=True)
        self.line=OnscreenText(parent=self.root,pos=(0,-.801),scale=.063,fg=(1,.98,.9,1),mayChange=True)
        self.help=OnscreenText(parent=self.root,pos=(0,-.945),scale=.035,fg=(.78,.82,.85,1),text='E / X    NEXT           SPACE / A    SKIP')
        self.next_line()
        self.step(0)
    def next_line(self):
        if self.index>=0 and self.age<.28:return
        if self.sound:self.sound.stop()
        self.index+=1;self.age=0
        if self.index>=len(self.lines):self.finish();return
        who,text,clip=self.lines[self.index]
        self.name.setText(who);self.line.setText(text)
        self.line.setScale(min(.063,1.85*self.a.getAspectRatio()/self.line.textNode.getWidth()))
        self.sound=self.a.voices.play(self,who,text)
        self.duration=max(3.,1.25+len(text)*.055)
        if self.sound:
            self.duration=max(2.,self.sound.length()+.38)
            return
        from random import choice
        pool=[k for actor,k in self.m.sounds if actor==who]
        recent=self.m.recent[who]
        fresh=[k for k in pool if k not in recent and (k.startswith('corner_') or k==clip)]
        if not fresh:fresh=[k for k in pool if k not in recent] or pool
        key=choice(fresh) if fresh else clip
        recent.append(key)
        if len(recent)>min(4,len(pool)-1):recent.pop(0)
        self.sound=self.m.sounds.get((who,key))
        if self.sound:self.sound.play()
    def step(self,dt):
        self.t+=dt;self.age+=dt
        a=self.a
        if self.age>self.duration:
            self.next_line()
            if self.index>=len(self.lines):return
        t=self.t
        x,y=POST;z=0.;mode='sit';walk=False
        if self.lines is INTRO and t<3:
            f=max(0,min(1,(t-1.3)/.65))
            x=BIN[0]-.81*f;y=BIN[1]-.37*f;z=(1-f)*(1+1.82*f)
            if t>1.1:mode=''
            if t>1.95:
                u=ease((t-1.95)/1.05);walk=True
                x+=u*(POST[0]-x);y+=u*(POST[1]-y)
        # Render both actors on the clear patch beside the porch, regardless of approach.
        saved=a.x,a.y,a.alt
        a.x,a.y,a.alt=-7.065,-17.59,0.
        self.m.pose(dt,x,y,z,mode,walk)
        a.facing=atan2(x-a.x,a.y-y)
        a.kitty.update(a,dt)
        bw=self.lines[self.index][0]==BW
        if bw:
            height=self.m.g['foot_level'](x,y)+z+(.74 if mode else .59)
            a.camera.setPos(x-.96,-y+1.38,height+.14+.05*sin(t))
            a.camera.lookAt(x,-y,height-.055)
        else:
            h=self.m.g['foot_level'](a.x,a.y)+.43
            a.camera.setPos(a.x+.85,-a.y-1.23,h+.14)
            a.camera.lookAt(a.x,-a.y,h)
        a.x,a.y,a.alt=saved
    def finish(self):
        a=self.a
        if self.sound:self.sound.stop()
        a.voices.stop(self)
        self.root.removeNode()
        for n in self.hidden:n.show()
        a.yaw,a.pitch,a.facing,a.catview=self.view
        a.crossing=None;a.centered=False;a.immunity=max(3.,a.immunity)
        a.keys.clear();a.action_keys={'e'}
        if self.lines is INTRO:self.m.progress(1)
        elif self.lines is RETURN:self.m.progress(5)
        a.advance(0,0)
