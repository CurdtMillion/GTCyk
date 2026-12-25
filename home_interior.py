"""YK's playable home. Local x east, y south. City simulation rests indoors."""
from math import sin, cos, pi, hypot, atan2, ceil


Z=0


class Home:
    def __init__(self,g):
        self.solids=[]
        old=g.get('mesh')
        g['mesh']=g['Mesh']()
        def box(x,y,z,w,d,h,c,solid=False):
            g['box'](x,y,Z+z,w,d,h,c)
            if solid:self.solids.append((x,y,w*.5,d*.5,z+h))
        def disk(x,y,z,r,h,c):
            g['round_shape'](x,y,[(Z+z,r),(Z+z+h,r)],c,24)
            g['mesh'].face(c,*[(x+r*cos(i*pi/12),y+r*sin(i*pi/12),Z+z+h) for i in range(24)])
        wood='704533';oak='ba7949';ivory='fff0cc';green='276365';ink='292c35'
        # Oak boards, paneled walls and a cut-through to the kitchen.
        box(0,0,-.09,14,10,.08,wood)
        for j in range(40):
            for i in range(-1,6):
                x=-7+i*2.8+(j%3)*.83
                left,right=max(-7,x),min(7,x+2.8)
                if right>left:box((left+right)/2,-4.875+j*.25,-.02,right-left-.007,.246,.02,
                                  ('c88a55','db9f67','d4985e','c28754')[(i+j*3)%4])
        box(0,0,3.4,14,10,.1,'fce6bb')
        def wall(x,y,w,d):
            box(x,y,0,w,d,3.4,'ead2ac',True)
            # Separate heights and project trim beyond the panel faces.
            box(x,y,.13,w+.04,d+.04,.76,'62908a')
            for z,h in ((0,.13),(.89,.065),(3.26,.14)):
                box(x,y,z,w+.075,d+.075,h,ivory)
        for s in (-1,1):
            wall(s*7,0,.14,10)
            if s==1:wall(0,5,14,.14)
            wall(2,s*3.1,.17,3.8)
        wall(-6.1,-5,1.8,.14)
        wall(1.9,-5,10.2,.14)
        box(-4,-5,0,2.4,.14,.95,green)
        box(-4,-5,2.75,2.4,.14,.65,'ead2ac')
        box(2,0,2.6,.2,2.5,.8,ivory)
        for s in (-1,1):box(2,s*1.2,0,.24,.13,2.65,ivory)
        # Brass latch, recessed panels and striped mat.
        box(0,-4.88,0,1.68,.11,2.68,ivory)
        box(0,-4.79,0,1.46,.1,2.56,green)
        for s in (-1,1):
            for z in (.29,1.4):
                box(.34*s,-4.727,z,.56,.04,.89,'397978')
                box(.34*s,-4.70,z+.055,.46,.024,.78,'255458')
        box(.58,-4.63,1.05,.12,.14,.12,'ffbd49')
        box(0,-4.13,.003,1.78,.98,.014,'8d4332')
        for s in (-1,1):box(0,-4.13+s*.36,.018,1.78,.046,.006,'ecb677')
        for x in (-4,4.6):
            if x<0:
                for s in (-1,1):box(x+s*1.22,-4.85,1,.16,.15,1.8,ivory)
                box(x,-4.86,1.98,2.44,.14,.8,ivory)
                box(x,-5.32,.9,2.85,.1,1.24,'92cce7')
                box(x,-5.23,.9,2.82,.1,.38,'8bb85e')
                box(x,-5.14,1.28,2.8,.07,.13,'636b74')
                for j in range(5):box(x-1.1+j*.55,-5.05,1.1,.08,.08,.4,ivory)
                self.solids.append((x,-4.86,1.27,.16,3.4))
            else:box(x,-4.86,1,2.75,.14,1.79,ivory)
            box(x,-4.77,1.97 if x<0 else 1.1,2.55,.06,.72 if x<0 else 1.59,'9ed9ee')
            box(x,-4.724,1.95 if x<0 else 1.1,.065,.04,.75 if x<0 else 1.6,ivory)
            box(x,-4.72,1.88,2.56,.05,.06,ivory)
            box(x,-4.65,.95,3,.48,.1,ivory)
            box(x,-4.56,2.85,3.5,.08,.07,wood)
            for s in (-1,1):
                for j in range(6):box(x+s*(1.14+j*.085),-4.56+.03*(j%2),.73,.09,.08,2.1,('cf6547','b55339')[j%2])
        # Woven rug, sofa, cushions, coffee table and a stack of books.
        for i,c in enumerate(('853e37','f1b664','a74431','ffce87','ac4939')):
            box(-2.25,.4,.004+i*.003,5.65-i*.21,4.35-i*.21,.003,c)
        for j in range(11):
            for s in (-1,1):box(-4.48+j*.44,.4+s*1.47,.02,.15,.15,.004,'ecaa5f')
        box(-5.92,.32,0,1.48,4.25,.48,green,True)
        box(-6.51,.32,.42,.33,4.25,.94,'245457',True)
        for j in (-1,0,1):
            box(-5.75,.32+j*1.26,.48,1.12,1.23,.22,'408889',True)
            box(-6.23,.32+j*1.26,.7,.23,1.23,.54,'367675',True)
        for s in (-1,1):
            box(-5.91,.32+s*2,.48,1.47,.27,.5,green,True)
            box(-5.96,.32+s*1.44,.71,.29,.64,.58,'f1ae44',True)
        for dx in (-.52,.52):
            for dy in (-.86,.86):box(-3.32+dx,.28+dy,0,.1,.1,.55,wood)
        box(-3.32,.28,.55,1.32,2.04,.12,oak,True)
        for j,c in enumerate((green,ivory,'964437')):box(-3.5,-.25,.67+.04*j,.38,.52,.04,c,True)
        # TV console, speakers and framed abstract print.
        box(1.26,3,0,.87,2.68,.58,wood,True)
        box(1.45,3,.58,.14,2.38,1.43,ink,True)
        box(1.37,3,.67,.04,2.21,1.26,'385268')
        for y in (2,4):box(1.06,y,.58,.22,.33,.47,ink,True)
        for i,c in enumerate((wood,ivory,green)):
            box(-3.7,4.87-i*.055,1.31+i*.1,2.5-i*.21,.05,1.64-i*.2,c)
        box(-3.33,4.72,2.03,.48,.06,.48,'ffbc47')
        # Kitchen, counters, fridge and dining furniture.
        for j in range(12):
            for i in range(6):box(2.12+i*.79+.395,-4.81+j*.8+.4,.001,.788,.798,.012,('eadfc3','a4bcb0')[(i+j)%2])
        for j in range(5):
            y=-3.92+j*1.03
            box(6.36,y,0,1.04,1,.98,green,True)
            box(5.82,y,.13,.06,.89,.71,'458584')
            box(5.75,y,.69,.08,.32,.05,'ffd077')
            box(6.43,y,1.69,.77,1,.93,green,True)
        box(6.34,-1.86,.98,1.17,5.2,.1,ivory,True)
        box(6.25,-2,1.08,.77,1.18,.035,ink)
        for i in (-1,1):
            for j in (-1,1):disk(6.25+i*.19,-2+j*.29,1.12,.15,.02,'686775')
        box(6.18,1.64,0,1.36,1.48,2.45,'ecdfbc',True)
        box(5.48,1.64,1.67,.05,1.48,.055,ink)
        box(5.42,2.18,.67,.09,.09,.84,wood)
        box(4.12,2.95,0,.32,.32,.88,wood)
        box(4.12,2.95,.88,2.1,1.42,.12,oak,True)
        for y in (1.72,4.16):
            box(4.12,y,.03,.74,.72,.48,wood,True)
            box(4.12,y,.51,.74,.72,.08,'f8ad45',True)
        for y,c in ((-2.7,'80cbdf'),(-2.02,'8c4828')):
            disk(2.55,y,.02,.268,.15,'e79642')
            disk(2.55,y,.171,.22,.01,c)
        # YK's bed.
        disk(-1,2.92,0,.84,.085,'843c31')
        disk(-1,2.92,.085,.74,.048,'f3be73')
        self.solids.append((-1,2.92,.72,.72,.133))
        self.node=g['mesh'].finish()
        self.node.setColorScaleOff(3)
        self.node.setPythonTag('room',self.solids)
        g['mesh']=old

