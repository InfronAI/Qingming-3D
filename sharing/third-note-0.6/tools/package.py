from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib

base=Path(__file__).resolve().parents[1]

def package(src,folder,suffix):
    root=base/src
    archive=base/('Qingming-0.6-'+suffix+'.zip')
    paths=[]
    lines=[]
    for f in sorted(root.rglob('*')):
        rel=f.relative_to(root)
        if any(s.startswith('.') or s=='__pycache__' for s in rel.parts) or f.suffix in ('.pyc','.pyo') or str(rel)=='SHA256SUMS':continue
        if f.is_symlink():raise ValueError(f)
        if not f.is_file():continue
        data=f.read_bytes()
        if any(k in data for k in (b'/Users/apple/',b'/Volumes/',b'BEGIN PRIVATE KEY',b'TODO:')):raise ValueError(f)
        if f.suffix=='.py':compile(data,str(rel),'exec')
        lines.append(hashlib.sha256(data).hexdigest()+'  '+rel.as_posix()+'\n')
        paths.append(f)
    ledger=root/'SHA256SUMS'
    ledger.write_bytes(''.join(lines).encode('utf8'))
    temp=archive.with_suffix('.zip.tmp')
    with ZipFile(temp,'w',compression=ZIP_DEFLATED,compresslevel=5) as z:
        for f in paths+[ledger]:
            z.write(f,folder+'/'+f.relative_to(root).as_posix())
    with ZipFile(temp) as z:
        failed=z.testzip()
        if failed:raise ValueError(failed)
    temp.replace(archive)
    print(archive.name,len(paths),archive.stat().st_size,flush=True)

if __name__=='__main__':
    package('kit','Qingming-0.6-Skills','Skills')
    package('reels','Reels','Reels')
