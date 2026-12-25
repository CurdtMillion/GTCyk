"""Shared interaction prompt and last-active input selection."""
class InteractionPrompt:
    def __init__(self):
        self.device = 'keyboard'
        self.alpha = 0.
        self.text = ''

    def activity(self, device):
        self.device = device

    def update(self, choice, dt):
        if choice:
            self.text = '  [' + ('X' if self.device == 'controller' else 'E') + ']  ' + choice[1] + '  '
        target = 1. if choice else 0.
        step = max(0., dt) * 8
        self.alpha += max(-step, min(step, target-self.alpha))
        return self.text, self.alpha
