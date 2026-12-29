import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from city_visuals import read_level,sun,NAMES

class VisualTests(unittest.TestCase):
    @patch.dict('os.environ',{'YK_SAFE_GRAPHICS':'0'})
    def test_preferences(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            self.assertEqual(read_level(root),1)
            for i,name in enumerate(NAMES):
                (root/'graphics.txt').write_text(name)
                self.assertEqual(read_level(root),i)
            (root/'graphics.txt').write_text('broken')
            self.assertEqual(read_level(root),1)
    @patch.dict('os.environ',{'YK_SAFE_GRAPHICS':'1'})
    def test_safe(self):
        self.assertEqual(read_level(Path('.')),0)
    def test_daylight(self):
        self.assertEqual(sun(22*60)[3],0)
        self.assertEqual(sun(12*60)[3],1)
        self.assertGreater(sun(8*60)[0],0)
        self.assertLess(sun(17*60)[0],0)
