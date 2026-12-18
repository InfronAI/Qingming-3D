"""Build Blender sets from the portable, read-only studio template."""
import argparse, json, os, shutil, subprocess as sp, sys
from pathlib import Path
HOME=Path(__file__).resolve().parent
STUDIO=HOME.parent/'assets/studio'
def read(path):return json.loads(path.read_text(encoding='utf-8'))
def require(ok,note):
    if not ok:raise ValueError(str(note))
def main():
    db=read(STUDIO/'scenes.json')
    ap=argparse.ArgumentParser(description='从几何和动作脚本重建 0.6 的原生场景')
    ap.add_argument('scene',choices=['all',*db],default='pact',nargs='?')
    ap.add_argument('--out',type=Path,default=Path('stage-output'),help='不存在的新目录')
    ap.add_argument('--blender',default=os.environ.get('BLENDER','blender'))
    ap.add_argument('--still',type=int,help='单场试渲的 Blender 帧号，从 1 开始')
    ap.add_argument('--engine',choices=['cycles','metal'],default='cycles')
    ap.add_argument('--threads',type=int,default=3)
    a=ap.parse_args()
    binary=shutil.which(a.blender)
    if not binary and a.blender=='blender' and sys.platform=='darwin':
        binary=shutil.which('/Applications/Blender.app/Contents/MacOS/Blender')
    require(binary,'需要 Blender 4.5。用 --blender 指定可执行文件的完整路径')
    require(1<=a.threads<=64,'线程数应为 1 到 64')
    keys=list(db) if a.scene=='all' else [a.scene]
    if a.still is not None:
        require(len(keys)==1 and 1<=a.still<=db[keys[0]]['frames'],'请指定一场戏及有效的场内帧号')
        require(a.engine!='metal' or sys.platform=='darwin','Metal 试拍需要 Mac 和 clang++')
    path=a.out.resolve()
    require(not path.exists(),'输出目录已存在，请换一个新的 --out')
    require(STUDIO not in path.parents,'输出目录不能放在模板内')
    shutil.copytree(STUDIO,path,ignore=shutil.ignore_patterns('__pycache__','.DS_Store'))
    for d in ['scenes','work']:(path/d).mkdir(exist_ok=True)
    def run(script,*args,blend=None):
        cmd=[binary,'-b','--factory-startup','--disable-autoexec','-t',str(a.threads)]
        if blend:cmd.append(str(blend))
        cmd+=['--python-exit-code','1','-P',str(script),'--',*map(str,args)]
        sp.run(cmd,cwd=path,check=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1'))
    report={}
    for key in keys:
        spec=db[key]
        print('搭景',key,spec['name'],flush=True)
        run('src/play.py',key,'save')
        run('src/contact6.py',key)
        cast=read(path/'review/acting'/(key+'.json'))
        b=read(path/'review/blocking'/(key+'.json'))
        require(spec['frames']==b['frames']==cast['count'] and spec['cuts']==cast['cuts'],key)
        require(sorted(spec['keys'])==sorted(cast['lines'])==sorted(b['audible_face']),key)
        for pt in b['beats']:require(abs(pt['mm'])<=1 and pt['in_frame'],pt)
        for pt in b['whistles']:require(pt['purse']>=.95 and pt['visible'],pt)
        report[key]=dict(frames=b['frames'],cuts=cast['cuts'],drum_frames=[x['i']+1 for x in b['beats']],
                         whistle_or_puff=[x['i']+1 for x in b['whistles']],sha256=cast['sha256'])
        if a.still is not None:run(HOME/'still.py',a.still,a.engine,blend=path/'scenes'/(key+'.blend'))
    if {'sale','answer'}<=set(keys):run('src/handcheck6.py')
    (path/'checked.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print('已生成',len(keys),'场，共',sum(x['frames'] for x in report.values()),'帧。工程位于',path/'scenes')
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,sp.CalledProcessError) as e:sys.exit(str(e))
