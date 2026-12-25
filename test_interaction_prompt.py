import unittest
from interaction_prompt import InteractionPrompt

class PromptTests(unittest.TestCase):
    def test_switch_and_fade(self):
        p=InteractionPrompt()
        choice=(0,'Enter building',lambda:None)
        self.assertEqual(p.update(choice,1),('  [E]  Enter building  ',1))
        p.activity('controller')
        self.assertIn('[X]',p.update(choice,.1)[0])
        p.activity('keyboard')
        self.assertIn('[E]',p.update(choice,.1)[0])
        self.assertEqual(p.update(None,1)[1],0)
