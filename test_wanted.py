import unittest
from wanted import Alert,TIERS

class WantedTests(unittest.TestCase):
    def noise_fixture(self):
        from types import SimpleNamespace
        from wanted import Pursuit
        w=Pursuit.__new__(Pursuit)
        w.a=SimpleNamespace(x=1,y=2,cover=None)
        w.playing=lambda:True
        w.broadcast=lambda source:None;w.units=[];w.calls=[];w.clock=0;w.grace=0;w.alert=Alert()
        return w
    def test_noise(self):
        w=self.noise_fixture()
        for i in range(24):
            w.clock+=1
            w.alert.step(1,False,False)
            w.meow()
            self.assertEqual(w.alert.level,min(5,(i+1)//4))
        self.assertEqual(w.last,(1,2))
        self.assertEqual(w.alert.hidden,0)
    def test_spaced_calls(self):
        w=self.noise_fixture()
        for i in range(12):
            w.clock+=3
            w.meow()
        self.assertEqual(w.alert.level,0)
    def test_cover(self):
        w=self.noise_fixture();w.a.cover=True
        for i in range(8):w.meow()
        self.assertFalse(w.calls)
    def test_chase(self):
        a=Alert();a.report('Ride',2,2)
        a.step(17,True,False);a.step(1,False,False)
        a.step(17,True,False)
        self.assertEqual(a.level,2)
        a.step(1,True,False)
        self.assertEqual(a.level,3)
        self.assertFalse(TIERS[a.level][1])
        self.assertTrue(TIERS[4][1])
    def test_shed(self):
        a=Alert();a.report('Practice',10)
        for i in range(5,0,-1):
            self.assertEqual(a.level,i)
            a.step(TIERS[i][2],False,False)
        self.assertEqual(a.level,0)
    def test_capture(self):
        a=Alert();a.report('Ride',2)
        self.assertFalse(a.step(1,True,True))
        a.step(.1,True,False)
        self.assertFalse(a.step(.5,True,True))
        self.assertTrue(a.step(.7,True,True))
    def test_dispatch(self):
        from types import SimpleNamespace
        w=self.noise_fixture()
        w.last=(0,0);w.bark=None
        w.units=[SimpleNamespace(x=x,y=0,sent=False,dog=dog) for x,dog in [(42,False),(24,False),(12,True),(30,False)]]
        w.alert.level=2;w.assign()
        self.assertEqual([u.x for u in w.units if u.sent],[24])
        w.alert.level=3;w.assign()
        self.assertEqual([u.x for u in w.units if u.sent],[24,30])
        w.alert.level=4;w.assign()
        self.assertEqual([u.x for u in w.units if u.sent],[24,12,30])
        w.alert.level=0;w.assign()
        self.assertFalse(any(u.sent for u in w.units))
    def test_tip(self):
        from types import SimpleNamespace
        w=self.noise_fixture()
        w.last=(30,0);w.tip=0
        w.a.street_life=SimpleNamespace(people=[SimpleNamespace(x=0,y=0,route=1)])
        w.a.tree=None;w.a.alt=0;w.a.sneaking=True
        w.visible=lambda *args:True
        w.witness();self.assertEqual(w.last,(30,0))
        w.a.sneaking=False;w.witness()
        self.assertEqual(w.last,(1,2))
