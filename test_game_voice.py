from unittest import TestCase
from types import SimpleNamespace
from unittest.mock import Mock
from game_voice import Voices,ROOT

class VoiceTests(TestCase):
    def setUp(self):
        self.app=Mock()
        self.v=Voices(self.app)
    def test_cast(self):
        import welcome,neighborhood,interior_manager
        from footpaths import NAMES
        for role,line,_ in welcome.INTRO+welcome.RETURN+welcome.FOLLOW:
            self.assertIn(line,self.v.lines[role])
        for group in neighborhood.LINES.values():
            for line in group:self.assertIn(line,self.v.lines[welcome.BW])
        for _,line,_ in interior_manager.OPENING_CARDS:
            self.assertIn(' '.join(line.split()),self.v.lines['NARRATOR'])
        for name in NAMES:
            self.assertEqual(set(self.v.lines[name]),set(self.v.lines['Jo']))
            self.assertEqual(len(self.v.lines[name]),6)
        for voice in self.v.lines.values():
            for path in voice.values():self.assertEqual((ROOT/path).read_bytes()[:4],b'OggS')
    def test_replace_and_skip(self):
        first,second=Mock(),Mock()
        for clip in (first,second):clip.length.return_value=2
        self.app.loader.loadSfx.side_effect=[first,second]
        a,b=object(),object()
        line=next(iter(self.v.lines['Jo']))
        self.v.play(a,'Jo',line);self.v.play(b,'Wes',line)
        first.stop.assert_called_once()
        self.v.stop(a);second.stop.assert_not_called()
        self.v.stop(b);second.stop.assert_called_once()
        self.assertIsNone(self.v.current)
    def test_missing(self):
        self.assertIsNone(self.v.play(self,'UNKNOWN','...'))
        self.app.loader.loadSfx.assert_not_called()
