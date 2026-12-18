"""Rebuild dialogue and captions from separate sources. No network, plugins or pip."""
from pathlib import Path
import argparse, hashlib, json, shutil, subprocess as sp, sys, wave, array, re, math
ASSETS=Path(__file__).resolve().parent.parent/'assets'
FPS=24
SR=48000
B=SR//FPS
def read(p):return json.loads(p.read_text(encoding='utf8'))
def put(p,text):p.write_text(text,encoding='utf8')
def need(ok,msg):
    if not ok:raise ValueError(str(msg))
def sha(buf):return hashlib.sha256(buf).hexdigest()
def decode(p):
    with wave.open(str(p)) as f:
        need((f.getnchannels(),f.getframerate(),f.getsampwidth())==(2,SR,3),p)
        data=f.readframes(f.getnframes())
        need(len(data)==6*f.getnframes(),p)
    return array.array('i',(int.from_bytes(data[i:i+3],'little',signed=True) for i in range(0,len(data),3)))
def write(p,samples):
    with wave.open(str(p),'wb') as f:
        f.setnchannels(2);f.setsampwidth(3);f.setframerate(SR)
        pcm=b''.join(int(x).to_bytes(3,'little',signed=True) for x in samples)
        f.writeframes(pcm)
    return sha(pcm)
def stamp(n):
    ms=round(n*1000/FPS)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
def srt(rows,frames):
    text=[];prev=0
    for i,(a,b,caption) in enumerate(rows,1):
        need(prev<=a<b<=frames and caption.strip(),(a,b,caption))
        text.extend([str(i),stamp(a)+' --> '+stamp(b),caption,''])
        prev=b
    return '\n'.join(text)+'\n'
def demo(dest,options):
    info=read(ASSETS/'take.json')
    n=info['frames']
    lines=info['lines']
    index={x['id']:x for x in lines}
    need(len(index)==5 and n==408 and info['cuts']==[0,110,172,213,265,339],'场次或机位有误')
    gains={}
    for flag in options:
        key,sep,value=flag.partition('=')
        need(key in index and sep,'请使用 --gain three=-6 等形式')
        db=float(value)
        need(math.isfinite(db) and -100<=db<=12,'增益范围 −100 至 +12 dB')
        gains[key]=db
    room=decode(ASSETS/'room.wav')
    need(len(room)==n*B*2,'环境音长度有误')
    voices=array.array('i',[0])*len(room)
    for l in lines:
        k=l['id']
        need(re.fullmatch('[a-z]+',k),k)
        lo=l['clip_frame']*B*2
        samples=decode(ASSETS/(k+'.wav'))
        need(0<=lo<=l['first_sample']*2 and (l['first_sample']+l['samples'])*2<=lo+len(samples)<=len(room),k)
        db=gains.get(k,0)
        scale=0. if db==-100 else 10**(db/20)
        for i,s in enumerate(samples,lo):voices[i]+=round(s*scale)
    master=array.array('i',(a+b for a,b in zip(voices,room)))
    for values in (voices,master):
        need(max(values)<8388608 and min(values)>=-8388608,'音量过大，降低 --gain 后重试')
    dv=write(dest/'dialogue.wav',voices)
    h=write(dest/'mix.wav',master)
    if not gains:
        need(dv==info['dialogue_pcm_sha256'] and h==info['mix_pcm_sha256'],'混音与母版片段不一致')
    for lang in ['zh','en']:
        put(dest/(lang+'.srt'),srt([(l['start'],l['stop'],l[lang]) for l in lines],n))
    rows=[]
    for c in info['cc']:
        if 'id' in c:
            l=index[c['id']]
            caption='〔'+l['role']+'〕'+l['zh']
        else:caption=c['text']
        rows.append((c['start'],c['stop'],caption))
    put(dest/'cc.srt',srt(rows,n))
    put(dest/'mix.json',json.dumps(dict(frames=n,samples=n*B,pcm_sha256=h,match=h==info['mix_pcm_sha256'],gain_db=gains),indent=2))
    print('混音完成',n*B,'采样 / 声道', '与 0.6 原混音一致' if h==info['mix_pcm_sha256'] else '自定义增益',flush=True)
    return n
def ff(*args):
    sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-n',*map(str,args)],check=True)
def probe(path,frames,nchapters,size):
    data=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',str(path)]))
    def streams(kind):return [s for s in data['streams'] if s['codec_type']==kind]
    v,=streams('video');a,=streams('audio')
    need(v['avg_frame_rate']=='24/1' and int(v['nb_frames'])==frames and [v['width'],v['height']]==size,'画面时钟或尺寸不符')
    for s in (v,a):
        need(abs(float(s['start_time']))<.00003 and abs(float(s['duration'])-frames/FPS)<.00003,'音画起止时间错误')
    need(int(a['sample_rate'])==48000 and a['channels']==2,'声音格式不符')
    need(len(data['chapters'])==nchapters and len(streams('subtitle'))==3,'章节或字幕轨数不符')
    ff('-threads','2','-i',path,'-map','0:v','-map','0:a','-f','null','-')
def build(mode,dest,reels,gains,audio_only):
    if mode=='demo':
        frames=demo(dest,gains)
        if audio_only:return
    else:
        need(not audio_only and not gains,'--audio-only 和 --gain 只用于 demo')
        need(reels and (reels/'order.json').is_file(),'请用 --reels 指向解压后含 order.json 的目录')
    need(shutil.which('ffmpeg') and shutil.which('ffprobe'),'视频合成需要 FFmpeg、ffprobe。demo 音频与字幕已可单独生成。')
    if mode=='demo':
        args=['-i',ASSETS/'picture.mp4','-i',dest/'mix.wav']
        paths=[dest/(k+'.srt') for k in ('zh','en','cc')]
        extra=['-map','1:a:0','-map_metadata','-1','-map_chapters','-1','-metadata','title=第三声 · 两声鼓，一声哨','-metadata','comment=原创虚构，普通话由 AI 合成。']
        sub=2;chapters=0;size=[2160,1080]
    else:
        reels=reels.resolve()
        data=read(reels/'order.json')
        index={s['id']:s for s in data['scenes']}
        ids=data[mode];short=mode=='story'
        frames=5760 if short else 10800
        need(len(ids)==len(set(ids))==(26 if short else 63) and sum(index[k]['frames'] for k in ids)==frames,'镜头表与目标时长不符')
        script=['ffconcat version 1.0']
        for k in ids:
            need(re.fullmatch('[a-z0-9_-]+',k),k)
            clip=reels/'pictures'/(k+'.mp4')
            need(clip.is_file() and clip.stat().st_size,clip)
            path=clip.as_posix()
            need(not any(ch in path for ch in '\r\n'),'路径不能包含换行')
            if sys.platform=='win32':path='file:'+path
            script.append("file '"+path.replace("'","'\\''")+"'")
            script.append('duration %.9f'%(index[k]['frames']/FPS))
        listing=dest/'order.ffconcat'
        put(listing,'\n'.join(script)+'\n')
        args=['-f','concat','-safe','0','-protocol_whitelist','file','-i',listing]
        for bus in ['voices','room']:args+=['-i',reels/'sound'/(mode+'-'+bus+'.m4a')]
        args+=['-f','ffmetadata','-i',reels/'captions'/(mode+'.ffmeta')]
        paths=[reels/'captions'/(mode+'.'+k+'.srt') for k in ('zh','en','cc')]
        extra=['-filter_complex',f'[1:a][2:a]amix=inputs=2:normalize=0:duration=longest,atrim=end_sample={frames*B},asetpts=N/SR/TB[mix]',
               '-map','[mix]','-map_metadata','3','-map_chapters','3']
        sub=4;chapters=5 if short else 6;size=[1280,640]
    for p in paths:args+=['-i',p]
    args+=['-map','0:v:0',*extra,'-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-metadata:s:a:0','language=zho','-c:s','mov_text']
    for i,(lang,name) in enumerate([('zho','简体中文'),('eng','English'),('zho','中文 · 人物与音效')]):
        args+=['-map',f'{i+sub}:s:0',f'-metadata:s:s:{i}','language='+lang,f'-metadata:s:s:{i}','handler_name='+name,f'-disposition:s:{i}','default' if not i else '0']
    movie=dest/(mode+'.part.mp4')
    ff(*args,'-movie_timescale','24000','-video_track_timescale','24000','-movflags','+faststart+write_colr',movie)
    probe(movie,frames,chapters,size)
    target=dest/(mode+'.mp4')
    movie.rename(target)
    if mode!='demo':listing.unlink()
    print('通过整片解码',target,frames,'帧，3 条字幕')
def main():
    ap=argparse.ArgumentParser(description='第三声 · 从分轨和净画面重新剪辑')
    ap.add_argument('mode',choices=['demo','story','scroll'],nargs='?',default='demo')
    ap.add_argument('--out',type=Path)
    ap.add_argument('--reels',type=Path)
    ap.add_argument('--gain',action='append',default=[],metavar='ID=dB')
    ap.add_argument('--audio-only',action='store_true')
    a=ap.parse_args()
    dest=(a.out or Path(a.mode+'-output')).resolve()
    need(not dest.exists(),'输出目录已存在，换一个 --out 以保留旧作品')
    if a.mode!='demo':
        need(a.reels and (a.reels/'order.json').is_file(),'请用 --reels 指向解压后含 order.json 的目录')
    if a.mode!='demo' or not a.audio_only:
        need(shutil.which('ffmpeg') and shutil.which('ffprobe'),'请将 FFmpeg 和 ffprobe 加入 PATH。仅需混音时可运行 demo --audio-only')
    dest.mkdir(parents=True)
    build(a.mode,dest,a.reels,a.gain,a.audio_only)
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,KeyError,sp.CalledProcessError,wave.Error) as e:sys.exit(str(e))
