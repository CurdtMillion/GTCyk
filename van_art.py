from math import sin,cos,pi
from wanted import build

def vehicle(g,parent):
    box=g['box'];oval=g['round_shape']
    def body(m):
        box(0,0,.27,4.32,1.9,.67,'d7d5c9')
        box(-.46,0,.94,3.4,1.88,1.07,'eeeade')
        box(1.43,0,.94,.38,1.72,.8,'374f60')
        box(1.38,0,1.74,.31,1.84,.23,'e8e7db')
        for s in [-1,1]:
            box(.87,.95*s,1.11,.87,.028,.68,'324c58')
            box(-2.175,s*.464,.55,.04,.9,1.4,'ffffff' if s>0 else 'c3bcab')
            box(-2.205,s*.11,1,.04,.07,.19,'30353a')
            box(-2.2,s*.84,.63,.08,.14,.32,'c53324')
            box(2.17,s*.65,.67,.04,.34,.17,'fff3bc')
            box(-.3,.955*s,.42,3.66,.02,.09,'877e6e')
            box(.72,.96*s,.97,.18,.03,.045,'565e5c')
            for u in (-1.43,1.4):
                for j in range(16):
                    def p(k,r,d):return (u+r*cos(k*pi/8),s*d,.355+r*sin(k*pi/8))
                    m.face('20262a',p(j,.35,.79),p(j+1,.35,.79),p(j+1,.35,1),p(j,.35,1))
                    m.face('1c2226',p(0,0,1),p(j,.35,1),p(j+1,.35,1))
                    m.face('a0a6aa',p(0,0,1.01),p(j,.175,1.01),p(j+1,.175,1.01))
            for u,z,r in [(-.49,1.21,.20),(-.75,1.43,.064),(-.59,1.54,.076),(-.39,1.54,.076),(-.23,1.43,.064)]:
                m.face('278454',*((u+r*cos(j*pi/8),.97*s,z+r*sin(j*pi/8)) for j in range(16)))
        box(1.63,.44,1.04,.025,.33,.42,'976b40')
        box(1.65,.44,1.07,.02,.28,.36,'577887')
        box(1.672,.44,1.14,.02,.21,.18,'fff8de')
        for s in [-1,1]:
            box(1.674,.44+s*.08,1.31,.02,.05,.06,'fff8de')
            box(1.69,.44+s*.045,1.24,.012,.025,.025,'34483e')
        box(0,0,.22,4.47,1.96,.13,'37434a')
    return build(g,parent,body)

def evidence(g,parent):
    root=parent.attachNewNode('evidence')
    box=g['box'];oval=g['round_shape']
    def items(m):
        box(0,0,0,.52,.12,.038,'f59428')
        box(.21,0,.038,.12,.2,.05,'ffe08b')
        oval(0,-4,[(0,.27),(.17,.34),(.18,.29)],'889ca6',14)
        oval(0,-4,[(.17,.29),(.22,0)],'a66c37',12)
        box(0,4,-.1,.26,.24,1.2,'855638')
        for u,z,r in [(0,.7,.076),(-.085,.8,.025),(-.03,.84,.028),(.03,.84,.028),(.085,.8,.025)]:
            m.face('45da80',*((.135,u+r*cos(j*pi/8),z+r*sin(j*pi/8)) for j in range(16)))
    build(g,root,items)
    root.setPos(-96,40,g['foot_level'](-96,-40)+.04)
    return root
