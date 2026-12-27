import unittest
from types import SimpleNamespace as Record
from footpaths import Timetable,can_cross
from math import sin,cos

class Footpaths(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table=Timetable()

    def test_round_trip(self):
        t=self.table
        self.assertEqual(t.trips[6513][0],'Anytime Fitness')
        speed,out,back,dur=t.plan(6513)
        self.assertEqual(out,483)
        self.assertIsNone(t.locate(6513,out-1))
        self.assertIsNone(t.locate(6513,out+dur+5))
        self.assertEqual(t.locate(6513,out)[3],1)
        self.assertEqual(t.locate(6513,back)[3],-1)
        self.assertIsNone(t.locate(6513,back+dur+1))
        self.assertIn(6513,t.candidates(0,0))

    def test_route_lengths(self):
        for i,(_,offset,count,length) in enumerate(self.table.trips):
            self.assertAlmostEqual(self.table.point(i,count-1)[2],length,delta=.01)
            self.assertGreater(count,1)
            self.assertGreaterEqual(self.table.plan(i)[1],0)

    def test_crossing(self):
        tr=Record(signals=Record(time=0),cars=[])
        p=Record(life=Record(a=Record(traffic=tr),g=dict(sin=sin,cos=cos,aspect=lambda s,v,t:2 if v else 0)),x=0,y=0)
        self.assertFalse(can_cross(p,14,0,0))
        self.assertTrue(can_cross(p,0,14,0))
        tr.cars=[Record(x=-6,y=7,speed=7,t=0)]
        self.assertFalse(can_cross(p,0,14,-1))
        tr.cars[0].x=-50
        self.assertTrue(can_cross(p,0,14,-1))
