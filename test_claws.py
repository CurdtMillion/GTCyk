import unittest
from claws import Combat,Guard,damage
from types import SimpleNamespace
class ClawTests(unittest.TestCase):
    def test_collar(self):
        self.assertEqual(damage(20,True),15)
        self.assertEqual(damage(20,False),20)
    def test_knockdown(self):
        b=Guard(False);b.hit(55,2,True)
        self.assertEqual((b.hp,b.down),(30,2))
        b.hit(55,2,True);self.assertEqual((b.hp,b.fade),(0,4))
    def test_fetch(self):
        self.assertGreater(Guard(True).hp,Guard(False).hp)
    def test_checkpoint(self):
        c=Combat.__new__(Combat);c.label=SimpleNamespace(hide=lambda:None)
        c.a=SimpleNamespace(save_slot=lambda:None)
        c.load(None,True);self.assertTrue(c.collar)
        c.load(None);self.assertFalse(c.collar)
        c.teach()
        for step,k in enumerate(('dodge','combo','hiss','bite','pounce')):
            c.practice(k);c.load(c.save());self.assertEqual(c.step,step+1)
    def test_paws(self):
        from wanted import TIERS
        self.assertEqual([(a,b) for a,b,_ in TIERS[1:]],[(0,False),(1,False),(2,False),(2,True),(3,True)])
