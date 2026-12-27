"""Short, local reactions for streamed street furniture."""
from math import degrees, exp, sin, hypot
from collections import defaultdict

def name(kind,x,y):
    return f'{kind}_{x}_{y}'

def place(g,root,kind,x,y,t,n):
    from wanted import build
    box=g['box']
    node=root.attachNewNode(name(kind,x,y))
    node.setPos(x,-y,g['land'](x,y))
    node.setH(-degrees(t))
    if kind=='mail':
        pivot=node.attachNewNode('flag')
        pivot.setPos(.04,-.18,1.22)
        def flag(m):
            box(0,0,0,.035,.035,.32,'da4431')
            box(.06,0,.24,.15,.04,.09,'ed4834')
        build(g,pivot,flag)
        return
    green=n%2
    color='296654' if green else '37526c'
    def body(m):
        box(0,0,.06,.64,.60,.77,color)
        box(0,0,.831,.60,.56,.012,'101e24')
        for s in (-1,1):
            box(s*.30,0,.83,.04,.6,.14,color)
            box(0,s*.28,.83,.56,.04,.14,color)
            box(-.24,s*.29,0,.22,.075,.23,'23292c')
        box(-.323,0,.934,.086,.50,.062,'182d33')
    build(g,node,body)
    lid=node.attachNewNode('lid')
    lid.setPos(-.34,0,.97)
    def top(m):
        box(.34,0,0,.72,.66,.09,'25383e')
        m.face('192c31',(-.02,-.33,0),(.70,-.33,0),(.70,.33,0),(-.02,.33,0))
        box(.65,0,.026,.15,.24,.044,'43575b')
    build(g,lid,top)

def pose(kind,t):
    if kind=='flag':
        return 0,72*exp(-3.8*t)*sin(12*t)
    if kind=='land':
        return 1.8*exp(-6*t)*sin(22*t),0
    # Free swing and two diminishing rebounds against the rim.
    for start,duration,height in ((0,.56,65),(.56,.26,19),(.82,.13,5)):
        if start<=t<start+duration:
            u=(t-start)/duration
            return 10*exp(-3*t)*sin(16*t),-height*4*u*(1-u)
    return 10*exp(-3*t)*sin(16*t),0

class Reactions:
    def __init__(self,g):
        self.g=g;self.active={};self.near=set()
        self.mail=defaultdict(list)
        self.plots=defaultdict(list);self.touched=set();self.shakes={}
        from math import cos
        for key,rows in g.get('yards',{}).items():
            for kind,x,y,t,n in rows:
                for k in g['prop_cells'](x,y,4):
                    self.plots[k].append((key,kind,x,y,cos(t),sin(t),n))
        for rows in g['details'].values():
            for kind,x,y,*_ in rows:
                if kind=='mail':self.mail[g['prop_key'](x,y)].append((x,y))
    def start(self,kind,x,y):
        key=self.g['cell'](x,y)
        tile=self.g['loaded'].get(key)
        if tile is None:return
        node=tile.find('**/'+name('mail' if kind=='flag' else 'bin',x,y))
        if node.isEmpty():return
        pivot=node.find('flag' if kind=='flag' else 'lid')
        if pivot.isEmpty():return
        self.active[x,y]=(key,tile,node,pivot,kind,0.)
    def landing(self,x,y):
        for a,b,w,d,c,s,k in self.g['perches'].get(self.g['prop_key'](x,y),()):
            if k=='car' and abs((x-a)*c+(y-b)*s)<=w and abs((y-b)*c-(x-a)*s)<=d:
                tile=self.g['loaded'].get(self.g['cell'](a,b))
                if tile is not None:
                    node=tile.find('**/'+name('car',a,b)+'/chassis')
                    if not node.isEmpty():self.shakes[a,b]=(tile,node,'car',0.)
            if k=='bin' and abs((x-a)*c+(y-b)*s)<=w and abs((y-b)*c-(x-a)*s)<=d:
                self.start('land',a,b)
    def update(self,a,dt):
        touched=set()
        if not getattr(a,'fly',False) and not getattr(getattr(a,'interiors',None),'active',False) and getattr(a,'alt',0)<1.15:
            for key,kind,x,y,c,s,n in self.plots.get(self.g['prop_key'](a.x,a.y),()):
                u=abs((a.x-x)*c+(a.y-y)*s);v=abs((a.y-y)*c-(a.x-x)*s)
                if kind=='bed':
                    if u>.57 or v>1.5 or a.alt>.65:continue
                elif u>.29 or v>n/2+.17:continue
                tile=self.g['garden_nodes'].get(key)
                if tile is None:continue
                touched.add((x,y))
                if (x,y) in self.touched:continue
                node=tile.find(name(kind,x,y))
                if not node.isEmpty():self.shakes[x,y]=(tile,node,kind,0.)
        self.touched=touched
        for xy,(tile,node,kind,t) in list(self.shakes.items()):
            t+=dt
            if tile.isEmpty() or node.isEmpty():
                del self.shakes[xy];continue
            f=exp(-5*t)*sin(22*t) if t<1.1 else 0
            if kind=='car':node.setZ(-.055*f)
            else:node.setR((4 if kind=='fence' else 13)*f)
            if t>=1.1:del self.shakes[xy]
            else:self.shakes[xy]=(tile,node,kind,t)
        nearby=set()
        if a.sprinting and a.moving and a.grounded and not a.interiors.active and not a.fly:
            for key in self.g['prop_cells'](a.x,a.y,1.25):
                for x,y in self.mail.get(key,()):
                    if hypot(a.x-x,a.y-y)<1.25:
                        nearby.add((x,y))
                        if (x,y) not in self.near:self.start('flag',x,y)
        self.near=nearby
        for xy,(key,tile,node,pivot,kind,t) in list(self.active.items()):
            t+=dt
            if tile.isEmpty() or self.g['loaded'].get(key) is not tile:
                del self.active[xy];continue
            if t>=1.45:
                node.setP(0);pivot.setR(0);del self.active[xy];continue
            pitch,roll=pose(kind,t)
            node.setP(pitch);pivot.setR(roll)
            self.active[xy]=(key,tile,node,pivot,kind,t)
