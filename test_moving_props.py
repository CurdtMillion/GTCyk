from unittest import TestCase
from moving_props import Reactions,pose,name
from panda3d.core import NodePath
from types import SimpleNamespace
class PropTest(TestCase):
    def setUp(self):
        self.tile=NodePath('tile')
        self.g=dict(loaded={0:self.tile},cell=lambda *_:0,prop_key=lambda *_:0,
                    prop_cells=lambda *_:[0],details={0:[('mail',1,0)]},
                    perches={0:[(0,0,.36,.33,1,0,'bin')]})
        self.lid=self.tile.attachNewNode(name('bin',0,0)).attachNewNode('lid')
        self.flag=self.tile.attachNewNode(name('mail',1,0)).attachNewNode('flag')
        self.p=Reactions(self.g)
        self.a=SimpleNamespace(x=0,y=0,grounded=True,sprinting=True,moving=True,fly=False,interiors=SimpleNamespace(active=False))
    def test_motion(self):
        self.p.start('rattle',0,0)
        self.p.update(self.a,.28)
        self.assertAlmostEqual(self.lid.getR(),-65)
        self.assertNotEqual(self.flag.getR(),0)
        self.p.update(self.a,2)
        self.assertFalse(self.p.active)
        self.assertEqual(self.lid.getR(),0)
        self.assertEqual(self.flag.getR(),0)
    def test_unload(self):
        self.p.start('rattle',0,0)
        self.g['loaded'].clear()
        self.p.update(self.a,.1)
        self.assertFalse(self.p.active)
    def test_landing(self):
        self.p.landing(.15,.03)
        self.p.update(self.a,.06)
        self.assertNotEqual(self.lid.getParent().getP(),0)
        self.assertEqual(self.lid.getR(),0)
