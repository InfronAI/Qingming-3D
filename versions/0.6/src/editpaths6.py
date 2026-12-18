"""Shared edit paths. Keep this importable by Blender without site-packages."""
from production import OUTPUT,WORK,REVIEW

class Desk:
    def __init__(self,story,draft=False):
        self.story=story
        self.lines=65 if story else 98
        self.label='故事版' if story else '长卷版'
        self.name='Third-Note-Story' if story else 'Third-Note'
        self.lab=WORK/'lab'
        self.stage=self.lab if draft else OUTPUT
        self.movie=(WORK/'dailies' if draft else OUTPUT)/(self.name+'.mp4')
        self.edit=self.stage/(self.name+'-Edit.blend')
        self.cues=OUTPUT/(self.name+'.cues.json')
        self.wav=OUTPUT/(self.name+'.wav')
        stem='Story-' if story else ''
        marker=stem.lower()
        self.bed=OUTPUT/'stems'/(stem+'Music-Effects.wav')
        self.voices=OUTPUT/'stems'/(stem+'Dialogue.wav')
        self.csv=OUTPUT/(stem+'Dialogue-Edit.csv')
        self.units=WORK/(marker+'units')
        self.record=REVIEW/(marker+'editing.json')
        self.report=(self.lab if draft else REVIEW)/(marker+'desk.json')
        self.scratch=self.lab/(stem+'DeskMix.wav')
        self.still=lambda ch:self.lab/(stem+'Desk-'+str(ch)+'.png')
