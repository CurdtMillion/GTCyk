import unittest
from casebook import Case,KEYS,ROUTE,pose
from van_lines import SCENES

class CaseTests(unittest.TestCase):
    def test_old_save(self):
        for d in (None,{},False,{'phase':'bogus'}):
            self.assertEqual(Case.restore(d),Case())
    def test_checkpoints(self):
        c=Case()
        for k in KEYS[1:]:
            c.advance(k)
            restored=Case.restore(c.save())
            self.assertEqual(restored.phase,'board' if k=='first' else k)
        with self.assertRaises(ValueError):c.advance('done')
    def test_evidence(self):
        c=Case('escape',True,False,True)
        self.assertEqual(c,Case.restore(c.save()))
        self.assertTrue(c.reached('search'))
        self.assertFalse(c.reached('done'))
    def test_geometry(self):
        for i in range(len(ROUTE)-1):
            self.assertEqual(pose(i,0)[:2],ROUTE[i])
            self.assertEqual(pose(i,1)[:2],ROUTE[i+1])
    def test_cast(self):
        from game_voice import Voices,ROOT
        v=Voices(None)
        for scene in SCENES.values():
            for who,text in scene:
                f=ROOT/v.lines[who][text]
                self.assertEqual(f.read_bytes()[:4],b'OggS')
