"""One foreground speech channel, with subtitles independent of audio availability."""
from pathlib import Path
import json
from panda3d.core import Filename

ROOT=Path(__file__).resolve().parent/'assets'/'voices'
class Voices:
    def __init__(self,app):
        self.app=app
        self.current=None
        self.owner=None
        try:self.lines=json.loads((ROOT/'lines.json').read_text(encoding='utf8'))
        except (OSError,ValueError):self.lines={}
        try:
            for name,rows in json.loads((ROOT/'van/lines.json').read_text(encoding='utf8')).items():
                self.lines.setdefault(name,{}).update(rows)
        except (OSError,ValueError):pass
        from van_lines import YK,LESSON
        self.lines.setdefault(YK,{}).update({line:f'claws/{i}.ogg' for i,line in enumerate(LESSON)})
    def stop(self,owner=None):
        if owner is not None and self.owner is not owner:return
        if self.current is not None:self.current.stop()
        self.current=self.owner=None
    def play(self,owner,who,text):
        self.stop()
        name=self.lines.get(who,{}).get(' '.join(text.split()))
        if not name or not (ROOT/name).is_file():return None
        clip=self.app.loader.loadSfx(Filename.fromOsSpecific(str(ROOT/name)))
        if not clip or clip.length()<=0:return None
        self.current=clip;self.owner=owner
        clip.setVolume(.95);clip.setTime(0);clip.play()
        return clip
    def dismiss(self):
        a=self.app
        if not a.playing or a.directory or a.atlas is not None:return
        if a.crossing:
            a.crossing.finish();return
        if a.interiors.active and a.interiors.cards and a.interiors.cards.index is not None:
            a.interiors.cards.stop();return
        self.stop()
        a.street_life.ttl=0;a.street_life.label.hide()
