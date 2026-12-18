"""Offline front door. Use the named helpers directly or through this launcher."""
from pathlib import Path
import argparse,hashlib,sys,subprocess,shutil
root=Path(__file__).resolve().parent
skills=root/'skills'
def check(base):
    base=base.resolve()
    ledger=base/'SHA256SUMS'
    entries=ledger.read_text(encoding='utf8').splitlines()
    if not entries:sys.exit('清单为空')
    for line in entries:
        expected,filename=line.split('  ',1)
        file=(base/filename).resolve()
        if base not in file.parents:sys.exit('清单路径无效')
        h=hashlib.sha256()
        with file.open('rb') as f:
            for part in iter(lambda:f.read(1<<20),b''):h.update(part)
        if expected!=h.hexdigest():sys.exit('文件有变动 '+filename)
    print(len(entries),'项通过核对',base)
def main():
    ap=argparse.ArgumentParser(description='第三声 0.6 · 离线复现工具')
    ap.add_argument('task',choices=['check','plan','stage','demo','story','scroll','install'])
    ap.add_argument('args',nargs=argparse.REMAINDER)
    a=ap.parse_args()
    if a.task=='check':
        check(root)
        for folder in a.args:check(Path(folder))
        return
    if a.task=='install':
        if len(a.args)!=1 or not Path(a.args[0]).is_dir():sys.exit('请给出一个已存在的项目文件夹')
        dest=Path(a.args[0]).resolve()/'.agents/skills'
        if skills in dest.parents:sys.exit('请选择包外的项目目录')
        selected=[skills/('qingming-'+k) for k in ('story','stage','cut')]
        if any((dest/f.name).exists() or (dest/f.name).is_symlink() for f in selected):sys.exit('已存在同名 Skill，未覆盖')
        check(root)
        for f in selected:shutil.copytree(f,dest/f.name,ignore=shutil.ignore_patterns('__pycache__','.DS_Store'))
        print('已复制到',dest)
        return
    area,name,args={'plan':('story','plan',[]),'stage':('stage','build',[])}.get(a.task,('cut','cut',[a.task]))
    code=skills/('qingming-'+area)/'scripts'/(name+'.py')
    sys.exit(subprocess.call([sys.executable,'-B',str(code),*args,*a.args]))
if __name__=='__main__':
    try:main()
    except OSError as e:sys.exit(str(e))
