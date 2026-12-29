"""Chapter-one checkpoint data. No render nodes or live traffic in saves."""
from dataclasses import dataclass
from math import hypot, atan2
POST=(-6.9,-15.65)
POLE=(-6.41,-115.64)
CLUES={'seal':(-96,-40),'bowl':(-96,-44),'paint':(-96,-36)}
ROUTE=((-1.9,-116),(-1.8,-101),(-2.6,-99),(-5,-98),(-50,-98),
       (-88,-97.5),(-91,-96),(-92,-93),(-92.5,-41))
STOPS=(0,4,8)
TASKS={
 'ready':'Find Big Whiskers on Roche',
 'dawn':'Reach the marked pole north of Baker',
 'board':'Board the white van or follow on foot',
 'first':'Follow the van along W Baker',
 'second':'Tail the van south on Harlan',
 'search':'Inspect the numbered seal on the verge',
 'escape':'Lose Animal Control with the seal',
 'return':'Meet Whiskers at the green bin',
 'done':'Follow That Van   /   Case open'}
KEYS=tuple(TASKS)

@dataclass
class Case:
    phase:str='ready'
    bowl:bool=False
    paint:bool=False
    roof:bool=False
    @classmethod
    def restore(cls,d):
        if not isinstance(d,dict) or d.get('phase') not in KEYS:return cls()
        return cls(d['phase'],*(d.get(k) is True for k in ('bowl','paint','roof')))
    def checkpoint(self):
        return {'first':'board','second':'second'}.get(self.phase,self.phase)
    def save(self):
        return dict(vars(self),phase=self.checkpoint())
    def reached(self,phase):
        return KEYS.index(self.phase)>=KEYS.index(phase)
    def advance(self,phase):
        if KEYS.index(phase)!=KEYS.index(self.phase)+1:raise ValueError((self.phase,phase))
        self.phase=phase

def pose(i,f):
    x,y=ROUTE[i];u,v=ROUTE[i+1]
    return x+(u-x)*f,y+(v-y)*f,atan2(v-y,u-x)
