"""Report trimmed candidate lengths, recognized text and very quiet passages.
A take is chosen explicitly in booth.py, not by the recognizer.
"""
from booth import *
def report():
    for line in LINES:
        choices=[]
        for f in sorted(T.glob(line.key+"-*.wav")):
            if not f.with_suffix('.json').exists():continue
            data=json.loads(f.with_suffix('.json').read_text())
            if data['params']['text']!=line.text:continue
            y=spoken(f)
            v=envelope(y)
            a=np.where(v>max(np.percentile(v,89)*.032,np.max(v)*.009))[0]
            dur=(a[-1]-a[0]+min(a[0],11)+min(len(v)-a[-1],14))*.005/(2**(line.pitch/12))
            text=scan(f)['text']
            correct=syllables(line.words)==syllables(text)
            flags=('⚠' if dur>line.room*1.13+.04 else '')+('+' if dur>line.room+.045 else '')
            choices.append(f'{int(f.stem.split("-")[-1])}={dur:.2f}{flags}'+('✓' if correct else text))
        if choices:print(f'{line.key:12} {line.room:4.2f} {line.words}',*choices,flush=True)
if __name__=='__main__':report()
