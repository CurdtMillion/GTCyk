import unittest
from types import SimpleNamespace
from interior_manager import InteriorManager
from interior_registry import register_interiors


class InteriorTests(unittest.TestCase):
    def setUp(self):
        self.app=SimpleNamespace(x=0,y=0,grounded=True,alt=0,ride=None,cover=None,allowed=lambda x,y:True)
        self.manager=InteriorManager(self.app,None)
        register_interiors(self.manager)
        self.room=self.manager.registry['yk_home']

    def test_entrance_range_and_access(self):
        self.assertEqual(len(list(self.manager.actions())),1)
        self.app.x=3
        self.assertEqual(list(self.manager.actions()),[])
        self.app.x=0
        self.app.allowed=lambda x,y:False
        self.assertEqual(list(self.manager.actions()),[])

    def test_collision(self):
        self.manager.active=self.room
        self.assertTrue(self.manager.clear(*self.room.spawn))
        self.assertFalse(self.manager.clear(7,0))
        self.manager.solids=[(-2.6,-2.5,.8,1.1,.65)]
        self.assertFalse(self.manager.clear(-2.6,-2.5))
        self.assertTrue(self.manager.clear(0,0))

    def test_exit_range(self):
        self.manager.active=self.room
        self.manager.x,self.manager.y=self.room.exit
        self.assertEqual(len(list(self.manager.actions())),1)
        self.manager.y=0
        self.assertEqual(list(self.manager.actions()),[])

    def test_duplicate_registration(self):
        with self.assertRaises(ValueError):register_interiors(self.manager)


if __name__=='__main__':unittest.main()
