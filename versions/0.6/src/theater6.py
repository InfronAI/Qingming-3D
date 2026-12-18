"""Produce a single file:// compatible screening page with both cue sheets.
There are no fetch calls, CDN assets, telemetry, or storage dependencies.
"""
from edit6 import *
from captions6 import minute
import sys
WEB=ROOT/'web'
CAST=[(L,'画红鱼，卖小鼓'),(C,'哥哥，擅吹口哨'),(K,'茶棚里的小客人'),(F,'等车的父亲'),(W,'红伞下的摊主')]
def relative(path):
    return path.relative_to(ROOT).as_posix()
def program(cut,draft=False):
    name='故事版' if cut is STORY else '长卷版'
    sheet=json.loads(cut.path('cues.json').read_text())
    home=WORK/'dailies' if draft else OUTPUT
    source=home/cut.movie.name
    share=source if draft else (STORY_SHARE if cut is STORY else SHARE)
    demand(source.exists(),source)
    demand(share.exists(),share)
    return dict(label=name,title=cut.title,src=relative(source),share=relative(share),
        time=minute(cut.seconds),seconds=cut.seconds,
        chapters=[dict(id=k,name=v,start=cut.t[k]) for k,v in cut.acts],
        shots=shot_table(cut),**sheet,
        size=round(source.stat().st_size/1e6,1),small=round(share.stat().st_size/1e6,1))
def page(draft=False):
    home=WORK/'ui' if draft else REVIEW
    film=dict(draft=draft,gallery=relative(home),fps=FPS,
       cast=[dict(id=i,name=ROLES[i][0],note=n) for i,n in CAST],note=NOTE,
       story=program(STORY,draft),scroll=program(LONG,draft))
    for child in ['cover.jpg','story.jpg']+['stills/'+str(k)+'.jpg' for k in [*NEW,*ROLES]]:
        demand((home/child).is_file(),child)
    code=json.dumps(film,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    result=(WEB/'show.html').read_text().replace('@@PROGRAM@@',code).replace('@@GALLERY@@',relative(home))
    result=result.replace('@@MOVIE@@',film['story']['src']).replace('@@BADGE@@','试映样片' if draft else '三维动画')
    result=result.replace('@@EDIT@@','' if draft else '<p>用 Blender 剪辑时，请保留工程旁的高清 MP4 和 stems 文件夹。</p>')
    target=ROOT/('.preview.html' if draft else 'index.html')
    publish(target,result)
    print(target,target.stat().st_size)
if __name__=='__main__':page('--draft' in sys.argv)
