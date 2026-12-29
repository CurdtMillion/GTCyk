import unittest
from types import SimpleNamespace as Obj
from claws import Combat,Guard

class RoofTests(unittest.TestCase):
    def fixture(self,ride,parked,alt=1.54):
        guard=Obj(x=1.24,y=0,dog=False,guard=Guard(False))
        w=Obj(units=[guard],playing=lambda:True,visible=lambda *p:True,
              g={'foot_level':lambda *p:0},alert=Obj(level=2),report=lambda *p:None)
        c=Combat.__new__(Combat)
        c.label=Obj(hide=lambda:None)
        c.load(None)
        c.a=Obj(x=0,y=0,ride=ride,alt=alt,on_vehicle=lambda:bool(ride or parked),
                street_life=Obj(people=[]),wanted=w,cover=False,tree=False,grounded=True,clear_pose=lambda:None)
        return c,guard.guard
    def test_moving(self):
        c,b=self.fixture(True,False)
        c.act('swipe')
        self.assertEqual(b.hp,66)
    def test_parked(self):
        c,b=self.fixture(False,True)
        c.act('bite')
        self.assertEqual(b.hp,39)
    def test_roof(self):
        c,b=self.fixture(False,False,5)
        c.act('swipe')
        self.assertEqual(b.hp,85)
    def test_distance(self):
        c,b=self.fixture(True,False)
        c.a.wanted.units[0].x=4
        c.act('swipe')
        self.assertEqual(b.hp,85)
