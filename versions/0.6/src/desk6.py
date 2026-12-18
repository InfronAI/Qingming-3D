"""Blender 4.5 VSE. The reference image and M&E are beside the project.
The independent 24-bit stereo lines, scripts and subtitle font are packed.
"""
import bpy,os,sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from third import WIDTH,HEIGHT,FPS,ROOT,NOTE,TITLE,NEW
from editpaths6 import Desk
from production import REVIEW,WORK,OUTPUT,demand,sha,save
DRAFT='--draft' in sys.argv
PLAN=Desk('--story' in sys.argv,DRAFT)
LAB,SOURCE,DEST=PLAN.lab,PLAN.movie,PLAN.edit
BOOK=json.loads(PLAN.record.read_text())
SHEET=json.loads(PLAN.cues.read_text())
START,CHAPTERS,FRAMES=BOOK['starts'],BOOK['chapters'],BOOK['frames']
demand(BOOK['name']==PLAN.name and FRAMES==(5760 if PLAN.story else 10800),PLAN.name)
FONT=ROOT/'assets/Voice-Serif.otf'
BED=PLAN.bed
HEADERS=['画面  ·  24 fps','音乐与环境声','对白  A','对白  B','中文字幕','English','人物与音效']
TAGS=[5,3,2,1,4,6,7]
def rel(p):return '//'+os.path.relpath(str(p),str(DEST.parent))
def style(s):
    s.select=False
    s.color_tag='COLOR_%02d'%TAGS[s.channel-1]
    if s.type=='SOUND':
        s.volume=1.0
        s.show_waveform=True
def caption(seq,font,lang,n,c):
    ch={'zh':5,'en':6,'cc':7}[lang]
    label=c[lang]
    clip=seq.strips.new_effect(f'{n:03} {lang} '+label.replace('\n',' '),'TEXT',ch,c['in']+1,frame_end=c['out']+1)
    clip.font=font
    clip.font_size=(56,49,49)[ch-5]
    clip.location=(.5,.108 if '\n' in label else .082)
    clip.wrap_width=.95
    clip.text=label
    clip.use_outline=True
    clip.outline_width=.052
    clip.outline_color=(.012,.009,.005,.992)
    clip.use_shadow=True
    clip.shadow_color=(.016,.012,.01,.91)
    clip.shadow_blur=.36
    clip.shadow_offset=.058
    clip.color=(1.,.963,.856,1.)
    style(clip)

def make():
    bpy.ops.wm.read_homefile(app_template='Video_Editing',use_factory_startup=True)
    bpy.context.preferences.filepaths.save_version=0
    sc=bpy.context.scene
    seq=sc.sequence_editor or sc.sequence_editor_create()
    sc.name='第三声 · '+PLAN.label+'对白剪辑'
    sc.frame_start=1
    sc.frame_end=FRAMES
    sc.frame_step=1
    sc.audio_volume=1.
    sc.sync_mode='AUDIO_SYNC'
    sc.view_settings.view_transform='Standard'
    sc.sequencer_colorspace_settings.name='sRGB'
    r=sc.render
    r.resolution_x=960 if DRAFT else WIDTH
    r.resolution_y=480 if DRAFT else HEIGHT
    r.resolution_percentage=100
    r.pixel_aspect_x=r.pixel_aspect_y=1.
    r.fps=FPS
    r.fps_base=1.
    r.use_motion_blur=r.use_stamp=r.use_compositing=False
    r.use_sequencer=True
    r.image_settings.file_format='FFMPEG'
    r.ffmpeg.format='MPEG4'
    r.ffmpeg.codec='H264'
    r.ffmpeg.constant_rate_factor='HIGH'
    r.ffmpeg.audio_codec='AAC'
    r.ffmpeg.audio_mixrate=48000
    r.ffmpeg.audio_bitrate=320
    r.ffmpeg.audio_channels='STEREO'
    font=bpy.data.fonts.load(str(FONT))
    font.name='第三声 · 字幕宋体'
    clips={}
    for rec in BOOK['clips']:
        path=PLAN.units/rec['file']
        demand(sha(path)==rec['sha256'],path)
        label=f"{rec['n']:02d}　{rec['role']}　{rec['text']}"
        strip=seq.strips.new_sound(label,str(path),rec['channel'],rec['first'])
        strip.sound.name=rec['file']
        style(strip)
        demand(strip.frame_final_end==rec['last']+1,label)
        clips[rec['id']]=strip
    for language in ['zh','en','cc']:
        for n,c in enumerate(SHEET['cc' if language=='cc' else 'lines'],1):caption(seq,font,language,n,c)
    bpy.data.texts.new('00　剪辑与混音说明').write(TITLE+'\n'+NOTE+'\n\n'
        f'请将本工程放在 {SOURCE.name} 的旁边，保留同目录下的 stems 文件夹。\n'
        f'第 1 轨是{PLAN.label}画面。第 2 轨是音乐和环境声。前两轨已锁定。\n'
        f'第 3、4 轨为 {PLAN.lines} 句带空间感的普通话。选择一句，按 N 可以调整音量。\n'
        '第 5 至 7 轨为中文、英文、人物与音效。默认只显示中文。切换时请关闭另外两轨。\n'
        '对白片段、字体和对白本已打包。剪辑从第 1 帧开始，每秒 24 帧。\n'
        '按空格播放。导出路径在 export 子目录，原片会保留。\n')
    for name,p in [('01　对白本',OUTPUT/'Dialogue.md'),('02　逐句时码',PLAN.csv),
                   ('03　长卷版分场',OUTPUT/'shots.csv'),('04　故事版分场',OUTPUT/'story-shots.csv'),
                   ('05　字库来源',ROOT/'assets/FONT-NOTICE.txt'),('06　字库许可',ROOT/'assets/OFL.txt')]:
        bpy.data.texts.new(name).write(p.read_text(encoding='utf-8-sig'))
    bpy.ops.file.pack_all()
    demand(len(bpy.data.sounds)==len(clips) and all(x.packed_file for x in bpy.data.sounds),'Pack voices')
    demand(font.packed_file,'Pack font')
    for c in clips.values():c.sound.filepath='//Dialogue/'+c.sound.name
    font.filepath='//../assets/Voice-Serif.otf'
    demand(sha(BED)==BOOK['bed'],'Music has changed')
    bg=seq.strips.new_sound('汴京 · 音乐与环境声',str(BED),2,1)
    style(bg)
    demand(bg.frame_duration==FRAMES,bg.frame_duration)
    bg.sound.filepath=rel(BED)
    picture=seq.strips.new_movie('第三声 · '+PLAN.label+'画面',str(SOURCE),1,1)
    style(picture)
    demand(picture.frame_final_duration==FRAMES and picture.fps==FPS,(picture.frame_final_duration,picture.fps))
    picture.filepath=rel(SOURCE)
    for index,name in enumerate(HEADERS,1):
        seq.channels[index].name=name
        seq.channels[index].mute=index in (6,7)
        seq.channels[index].lock=index<=2
    for n,(slug,name) in enumerate(CHAPTERS,1):
        if slug not in NEW:sc.timeline_markers.new(f'{n:02d}  {name}',frame=START[slug]*FPS+1)
    for n,s in enumerate(NEW.values(),1):sc.timeline_markers.new('戏 '+str(n)+' · '+s.title,frame=START[s.slug]*FPS+1)
    sc['说明']=NOTE
    sc['对白']=len(clips)
    sc['画面']=sha(SOURCE)
    sc['混音']=BOOK['mix']
    sc.frame_set(START['ant']*FPS+89)
    seq.active_strip=clips['mine']
    seq.active_strip.select=True
    for area in bpy.context.screen.areas:
        if area.type!='SEQUENCE_EDITOR':continue
        space=area.spaces.active
        space.show_region_ui=False
        space.show_region_channels=True
        space.show_seconds=True
        space.show_markers=True
        space.use_proxies=False
        space.use_zoom_to_fit=True
        w=next((v for v in area.regions if v.type=='WINDOW'),None)
        if w and space.view_type=='SEQUENCER':
            with bpy.context.temp_override(area=area,region=w):
                if bpy.ops.sequencer.view_all.poll():bpy.ops.sequencer.view_all()
    r.filepath='//export/'+PLAN.name+'-'
    DEST.parent.mkdir(exist_ok=True,parents=True)
    tmp=DEST.with_name('_'+DEST.name)
    bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True,relative_remap=False)
    demand(tmp.is_file(),tmp)
    tmp.replace(DEST)
    print('EDIT',DEST,DEST.stat().st_size,flush=True)

def verify():
    demand(Path(bpy.data.filepath).resolve()==DEST.resolve(),'Wrong project')
    sc=bpy.context.scene
    seq=sc.sequence_editor
    demand(sc.frame_end==FRAMES and sc.frame_start==1 and sc.render.fps==FPS and sc.render.fps_base==1.,'FPS')
    demand(sc['画面']==sha(SOURCE) and sc['混音']==sha(PLAN.wav) and BOOK['bed']==sha(BED),'Source mismatch')
    demand(len(sc.timeline_markers)==len(set(NEW)|{a for a,b in CHAPTERS}),'Markers')
    video,=[s for s in seq.strips if s.type=='MOVIE']
    bed,=[s for s in seq.strips if s.type=='SOUND' and s.channel==2]
    for path,media in [(video.filepath,SOURCE),(bed.sound.filepath,BED)]:
        demand(path.startswith('//') and Path(bpy.path.abspath(path)).resolve()==media.resolve(),path)
    demand(video.frame_final_duration==bed.frame_final_duration==FRAMES,'Duration')
    demand(all(seq.channels[ch].mute==(ch in [6,7]) for ch in range(1,8)),'Layer setup')
    clips=sorted((s for s in seq.strips if s.type=='SOUND' and s.channel>2),key=lambda s:s.frame_final_start)
    demand(len(clips)==len(BOOK['clips'])==PLAN.lines,'Spoken clips')
    for s,line in zip(clips,BOOK['clips']):
        demand(s.volume==1 and s.sound.packed_file and s.channel==line['channel'],line['id'])
        demand(hashlib.sha256(s.sound.packed_file.data).hexdigest()==line['sha256'],'Dialogue checksum')
        demand(s.frame_final_start==line['first'] and s.frame_final_end==line['last']+1,s.name)
    for lang,ch in [('zh',5),('en',6),('cc',7)]:
        expected=SHEET['cc' if lang=='cc' else 'lines']
        group=sorted([s for s in seq.strips if s.channel==ch],key=lambda x:x.frame_final_start)
        demand(len(group)==len(expected),lang)
        for strip,c in zip(group,expected):
            demand(strip.text==c[lang] and strip.frame_final_start==c['in']+1 and strip.frame_final_end==c['out']+1,strip.name)
            demand(strip.font.packed_file,strip.name)
    LAB.mkdir(parents=True,exist_ok=True)
    out=PLAN.scratch
    ok=bpy.ops.sound.mixdown(filepath=str(out),check_existing=False,container='WAV',codec='PCM',
        mixrate=48000,channels='STEREO',format='F32',accuracy=256)
    demand('FINISHED' in ok and out.exists(),ok)
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.resolution_percentage=100
    for n,ch in [(START['ant']*FPS+89,5),(START['pact']*FPS+184,7),(START['sale']*FPS+38,6)]:
        for j in [5,6,7]:seq.channels[j].mute=j!=ch
        sc.frame_set(n)
        sc.render.filepath=str(PLAN.still(ch))
        bpy.ops.render.render(write_still=True)
        demand(Path(sc.render.filepath).stat().st_size>60000,n)
    print('Checked',len(clips),'voices',len(seq.strips),'strips',flush=True)
if __name__=='__main__':
    if '--verify' in sys.argv:verify()
    else:make()
