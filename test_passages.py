from types import SimpleNamespace
from unittest import TestCase
from interior_manager import InteriorManager,Interior,Passage
from interior_registry import register_interiors

class PassageTests(TestCase):
    def setUp(self):
        self.events=[]
        self.app=SimpleNamespace(story=True,seen_outside=False,
            exit_window=lambda:self.events.append("intro"),
            travel_passage=lambda room,inward:self.events.append((room.name,inward)))
        self.m=InteriorManager(self.app,None)
        register_interiors(self.m,(-8,-15))
        self.home=self.m.registry['yk_home']

    def test_opening_is_once(self):
        self.m.active=self.home
        self.m.request_exit()
        self.app.seen_outside=True
        self.m.request_exit()
        self.assertEqual(self.events,['intro',(self.home.name,False)])

    def test_free_roam(self):
        self.app.story=False
        self.m.request_entry(self.home)
        self.m.active=self.home
        self.m.request_exit()
        self.assertEqual(self.events,[(self.home.name,True),(self.home.name,False)])

    def test_other_property(self):
        entry=Passage((0,1),(0,-1),(0,4.6),(0,2.5),(.63,.65))
        room=Interior('Test house',(15,12),passage=entry)
        self.m.register('other',room)
        self.assertEqual(entry.outdoor(room.entrance),((15,13),(15,11)))
        self.m.request_entry(room)
        self.m.active=room
        self.m.request_exit()
        self.assertEqual(self.events,[(room.name,True),(room.name,False)])
