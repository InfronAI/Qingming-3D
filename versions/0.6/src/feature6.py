"""Local production command for 第三声. Run from the version folder.
Commands that write review records are restricted to working editions.
"""
import os,sys,subprocess as sp,json,shutil,argparse
from pathlib import Path
from third import ROOT,NEW,ADDED,LINES,TITLE,MOVIE,START,FPS,FRAMES
from editpaths6 import Desk
from production import WORK,REVIEW,OUTPUT,EDITION,sha,demand

ACTIONS={
 'status':'查看场景、录音与两版影片的进度',
 'voices':'核对干声、台本和每人的发音时点',
 'act':'按分场重建原生动画，后面可接一项或多项场景代号',
 'proof':'用现有场景试拍各机位的开头、中间与结尾',
 'contact':'检查鼓槌接触、递鼓、口哨与人物在镜头中的位置',
 'render':'渲染指定场景或全部场景，已有的合格镜头会复用',
 'mix':'生成普通话、音乐与环境声、长卷及故事版混音',
 'captions':'生成两版的四套字幕、对白本、剪辑表及镜头表',
 'draft':'制作工作样片与 .preview.html，供检查节奏',
 'mux':'封装高清影片，可选 story 或 long',
 'phone':'生成带画内中文字幕的 MP4，可选 story、long 或 sample',
 'edit':'制作并复核两版独立对白剪辑工程，可选 story 或 long',
 'pages':'从正片取图，生成九场选帧和离线放映页',
 'native':'用 AVFoundation 检查章节和各镜头交界',
 'web':'用 Chrome 和 WebKit 打开本地放映页做交互测试',
 'test':'快速检查台本、跨版本时点和字幕逻辑',
 'check':'解码、验声、复核剪辑工程、原生播放及网页交互',
 'seal':'核对所有验收记录，更新本版目录说明和校验表',
 'verify':'从项目根目录校验本版全部清单',
 'all':'按现有场景与录音制作两版成片，复核后生成校验表'
}
def read(p):return json.loads(p.read_text())
def run(*args):
    words=list(map(str,args))
    print('+',' '.join(words),flush=True)
    sp.run(words,cwd=ROOT,check=True,env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',
                                           VECLIB_MAXIMUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1'))
def script(name,*args):run(sys.executable,'-Bu','src/'+name+'.py',*args)
def blender(module,args=(),blend=None):
    run(ROOT/'blend','-t','4',*([blend] if blend else []),'--python-exit-code','1','-P','src/'+module+'.py','--',*args)
def status():
    print(TITLE,'·',EDITION['id'],'·',EDITION['state'])
    print('长卷 07:30　故事 04:00　共',len(LINES),'句普通话，其中新增',len(ADDED),'句')
    ready=0
    for k,s in NEW.items():
        scene=REVIEW/'acting'/(k+'.json')
        frames=REVIEW/'frames'/(k+'.json')
        clip=WORK/'shots'/(k+'.mp4')
        mark='待建场'
        if s.path.exists() and scene.exists():
            rec=read(scene)
            digest=sha(s.path)
            if digest!=rec['sha256']:mark='场景有改动'
            else:
                mark='已建场'
                if frames.is_file():
                    log=read(frames)
                    if log['recipe']['scene']==digest and clip.exists() and sha(clip)==log['media']['sha256']:
                        mark='已出片'
                        ready+=s.count
                    elif log['recipe']['scene']!=digest:mark='待更新'
                if mark!='已出片':
                    trace=WORK/'log'/('render-'+k+'.log')
                    if trace.exists():
                        last=[line.split()[1] for line in trace.read_text(errors='replace').splitlines() if line.startswith('FRAME ')]
                        if last and int(last[-1])<s.count:mark+=f'　记录至 {last[-1]}/{s.count} 帧'
        t=START[k]
        print(f'{t//60:02d}:{t%60:02d}　{k:<7}　{s.title}　{mark}')
    print('已核对的新增画面',ready,'/',sum(s.count for s in NEW.values()),'帧')
    for p in ['Third-Note-Story.mp4','Third-Note.mp4','Third-Note-Story-Share.mp4','Third-Note-Share.mp4',
             'Third-Note.wav','Third-Note-Story.wav','Third-Note-Edit.blend','Third-Note-Story-Edit.blend','Dialogue.md']:
        f=OUTPUT/p
        if f.is_file():print('  output/'+p,'  %.1f MB'%(f.stat().st_size/1.e6) if f.stat().st_size>=1e6 else '  %.1f KB'%(f.stat().st_size/1.e3))
    print('可用空间 %.2f GiB'%(shutil.disk_usage(ROOT).free/2**30))
def stages(keys,cmd):
    for key in keys:
        s=NEW[key]
        if cmd=='act':
            blender('play',[key,'save'])
            blender('contact6',[key])
        elif cmd=='proof':
            demand(s.path.is_file(),f'先用 ./make act {key} 建场')
            blender('play',[key,'view'])
        elif cmd=='render':
            if not s.path.exists() or not (REVIEW/'acting'/(key+'.json')).exists():stages([key],'act')
            if not (REVIEW/'blocking'/(key+'.json')).exists():blender('contact6',[key])
            blender('expose6',[key],s.path)
        elif cmd=='contact':blender('contact6',[key])
def editor(create=True,subset=()):
    demand(set(subset)<={'both','story','long'},'使用 story 或 long')
    for key in ('story','long'):
        if subset and key not in subset and 'both' not in subset:continue
        paths=Desk(key=='story')
        args=['--story'] if paths.story else []
        if create:
            script('units6',*args)
            blender('desk6',args)
        blender('desk6',['--verify',*args],paths.edit)
        script('deskcheck6',*args)
def execute(cmd,params=()):
    if cmd=='status':status();return
    if cmd=='verify':run(ROOT.parents[1]/'project','verify',ROOT.name,'--full');return
    if cmd=='test':
        run(sys.executable,'-B','-m','unittest','discover','-s','tests','-p','test_*.py')
        return
    demand(EDITION['state']=='work','本版已归档')
    WORK.mkdir(exist_ok=True)
    (WORK/'lab').mkdir(exist_ok=True)
    (WORK/'log').mkdir(exist_ok=True)
    if cmd in ('act','proof','render','contact'):
        keys=list(dict.fromkeys(params or NEW))
        demand(set(keys)<=set(NEW),'场景代号可用 '+' '.join(NEW))
        stages(keys,cmd)
    elif cmd=='voices':script('checklines')
    elif cmd=='captions':script('captions6')
    elif cmd=='mix':
        script('mix6')
        script('short6')
    elif cmd in ('mux','phone'):
        subset=list(params) or (['both'] if cmd=='mux' else ['both','sample'])
        demand(set(subset)<={'both','story','long','sample'} and (cmd=='phone' or 'sample' not in subset),'使用 story 或 long')
        if cmd=='mux':
            if 'both' in subset or {'story','long'}<=set(subset):script('cut6')
            else:script('cut6','--'+subset[0])
        else:
            if 'both' in subset or 'story' in subset:script('phone6','--story')
            if 'both' in subset or 'long' in subset:script('phone6')
            if 'sample' in subset:
                script('phone6','--excerpt')
                script('minute6')
    elif cmd=='edit':editor(subset=params)
    elif cmd=='pages':
        script('gallery6')
        script('theater6')
    elif cmd=='draft':
        script('draft6')
        script('gallery6','--draft')
        script('theater6','--draft')
    elif cmd=='native':script('playback6')
    elif cmd=='web':script('playback6','--web')
    elif cmd=='check':
        execute('test')
        blender('handcheck6')
        script('quality6')
        script('media6')
        editor(False)
        execute('native')
        execute('web')
        script('release6','--check')
    elif cmd=='seal':script('release6')
    elif cmd=='all':
        for step in ('voices','captions','render','mix','mux','phone','edit','pages','check','seal','verify'):execute(step)
def main():
    context=argparse.ArgumentParser(prog='./make',description=TITLE,formatter_class=argparse.RawTextHelpFormatter,
       epilog='\n'.join('  '+k.ljust(11)+v for k,v in ACTIONS.items())+'\n\n  场景代号　'+' '.join(NEW))
    context.add_argument('command',nargs='?',choices=list(ACTIONS),default='status',metavar='命令')
    context.add_argument('options',nargs='*',metavar='场景或版本')
    args=context.parse_args()
    if args.options and args.command not in {'act','proof','contact','render','mux','phone','edit'}:context.error('此命令没有附加参数')
    execute(args.command,args.options)
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,sp.CalledProcessError) as exc:
        print('未完成',exc,file=sys.stderr)
        sys.exit(1)
