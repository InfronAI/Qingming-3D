"""Optional 24 second splice test using the first two actual scenes.
No file in output or review is touched. Run after rendering the opening.
Pass --mobile to test both two-pass H.264 settings and hard subtitles.
"""
from pathlib import Path
from unittest.mock import patch
import sys,subprocess as sp,tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import cut6
from edit6 import *
from captions6 import cues,identified,write
from media6 import probe,audio_check
from mix6 import MASTER

def trial():
    first=Cut('Splice-test','试放',[FILM['brook'],NEW['ant']],[('brook','城外'),('ant','第一次叫卖')])
    with tempfile.TemporaryDirectory(dir=WORK,prefix='splice-') as tmp:
        folder=Path(tmp)
        first.family=folder/first.name
        first.movie=folder/'proof.mp4'
        text=cues(first)
        cue=identified(first,text)
        inputs=[]
        options=[]
        for i,(k,language,title) in enumerate(cut6.SUBS):
            path=first.path(k+'.srt')
            publish(path,write(cue if k=='cc' else text,k,False))
            inputs.extend(['-i',str(path)])
            options+=['-map',str(i+1)+':s',f'-metadata:s:s:{i}','language='+language,
                     f'-metadata:s:s:{i}','handler_name='+title,f'-disposition:s:{i}','0']
        audio=folder/'tracks.mp4'
        sp.run([*cut6.FF,'-t','24','-i',str(MASTER),*inputs,'-map','0:a','-metadata:s:a:0','language=zho',
                *options,'-c:a','aac','-b:a','320k','-c:s','mov_text','-movie_timescale','24000',str(audio)],check=True)
        # The negative contains only the new opening at this stage.
        available=[s for s in CUT if s.slug not in NEW or s.slug=='ant']
        with patch.object(cut6,'CUT',available):
            report=cut6.assemble(first,cut6.SOURCE,audio,first.movie)
        cut6.verify(first,first.movie,report)
        print(probe(first.movie,24,2160,first,True))
        print(audio_check(first.movie,MASTER,24))
        print('Opening passed 576 packets, both source types, chapter and subtitle round trip.')
        if '--mobile' in sys.argv:
            import phone6,media6
            for short,width in ((False,1280),(True,1440)):
                out=folder/('Sample-%d.mp4'%width)
                story=first if short else STORY
                name='STORY_SHARE' if short else 'SHARE'
                with (patch.object(phone6,'REVIEW',folder),patch.object(phone6,'STORY',story),
                      patch.object(media6,'STORY',story),patch.object(media6,name,out)):
                    phone6.mobile(first,first.movie,out)
                    checked=media6.mobile(first)
                    demand(checked['width']==width and checked['ink']['captions']==len(text),checked)
                    print('Mobile passed',width,checked['ink'])
if __name__=='__main__':trial()
